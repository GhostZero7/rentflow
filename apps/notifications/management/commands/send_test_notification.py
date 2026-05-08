from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from datetime import timedelta

from apps.tenants.models import Tenant
from apps.payments.models import RentSchedule, Payment
from apps.notifications.services import NotificationService
from apps.notifications.providers.base import NotificationMessage
from apps.notifications.providers.email import DjangoEmailProvider


class Command(BaseCommand):
    help = 'Send a test notification to a tenant via configured provider or direct email.'

    def add_arguments(self, parser):
        parser.add_argument('--tenant-email', required=True, help='Tenant email to target')
        parser.add_argument(
            '--type',
            choices=['due', 'late', 'payment_confirmation', 'raw_email'],
            default='due',
            help='Type of notification to send',
        )
        parser.add_argument('--schedule-id', type=int, help='RentSchedule ID to use')
        parser.add_argument('--payment-id', type=int, help='Payment ID to use')
        parser.add_argument('--to', help='Direct email address for raw_email (overrides tenant email)')

    def handle(self, *args, **options):
        tenant_email = options.get('tenant_email')
        notif_type = options.get('type')
        schedule_id = options.get('schedule_id')
        payment_id = options.get('payment_id')
        direct_to = options.get('to')

        tenant = Tenant.objects.filter(email=tenant_email).select_related('landlord').first()
        if not tenant:
            raise CommandError(f"Tenant with email {tenant_email} not found.")

        service = NotificationService()

        if notif_type == 'due':
            schedule = None
            if schedule_id:
                schedule = RentSchedule.objects.filter(id=schedule_id).first()

            if not schedule:
                target_date = timezone.now().date() + timedelta(days=3)
                schedule = RentSchedule.objects.filter(
                    lease__tenant=tenant,
                    due_date=target_date,
                    status=RentSchedule.Status.PENDING,
                ).first()

            if not schedule:
                schedule = RentSchedule.objects.filter(
                    lease__tenant=tenant,
                    status=RentSchedule.Status.PENDING,
                ).order_by('due_date').first()

            if not schedule and tenant.get_active_lease():
                tenant.get_active_lease().generate_rent_schedules(months=3)
                schedule = RentSchedule.objects.filter(
                    lease__tenant=tenant,
                    status=RentSchedule.Status.PENDING,
                ).order_by('due_date').first()

            if not schedule:
                raise CommandError('No suitable RentSchedule found for due reminder.')

            service.send_rent_due_reminder(tenant, schedule)
            self.stdout.write(self.style.SUCCESS(f'Due reminder dispatched for schedule {schedule.id}'))
            return

        if notif_type == 'late':
            schedule = None
            if schedule_id:
                schedule = RentSchedule.objects.filter(id=schedule_id).first()

            if not schedule:
                schedule = RentSchedule.objects.filter(
                    lease__tenant=tenant,
                    status=RentSchedule.Status.LATE,
                ).order_by('due_date').first()

            if not schedule:
                # fallback: any overdue schedule
                schedules = RentSchedule.objects.filter(
                    lease__tenant=tenant,
                ).order_by('due_date')
                for s in schedules:
                    if s.is_overdue():
                        schedule = s
                        break

            if not schedule:
                raise CommandError('No suitable RentSchedule found for late reminder.')

            service.send_late_payment_reminder(tenant, schedule)
            self.stdout.write(self.style.SUCCESS(f'Late reminder dispatched for schedule {schedule.id}'))
            return

        if notif_type == 'payment_confirmation':
            payment = None
            if payment_id:
                payment = Payment.objects.filter(id=payment_id).first()
            if not payment:
                payment = tenant.get_payment_history().first()

            if not payment:
                raise CommandError('No Payment found for tenant to send payment confirmation.')

            rent_schedule = payment.rent_schedule
            service.send_payment_confirmation(tenant, rent_schedule, payment)
            self.stdout.write(self.style.SUCCESS(f'Payment confirmation dispatched for payment {payment.id}'))
            return

        if notif_type == 'raw_email':
            to_addr = direct_to or tenant.email
            if not to_addr:
                raise CommandError('No recipient email available for raw_email.')

            subject = 'RentFlow Test Email'
            body = 'This is a test email sent from the send_test_notification management command.'

            provider = DjangoEmailProvider()
            msg = NotificationMessage(
                message_body=body,
                notification_type='TEST_EMAIL',
                recipient_email=to_addr,
                subject=subject,
            )
            result = provider.send(msg)
            if result.success:
                self.stdout.write(self.style.SUCCESS(f'Raw email sent to {to_addr}'))
            else:
                raise CommandError(f'Email send failed: {result.error_message}')
            return

        raise CommandError('Unknown notification type')
