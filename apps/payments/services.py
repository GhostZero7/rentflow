from django.db import transaction
from django.utils import timezone
from core.exceptions import UnauthorizedAccessException
from .models import RentSchedule, Payment, PaymentSubmission


class PaymentService:
    """
    Core payment recording service.
    Records payment, updates schedule status, triggers notification.
    All operations are atomic.
    """

    def __init__(self, notification_service=None):
        # Lazy import avoids circular dependency
        if notification_service is None:
            from apps.notifications.services import NotificationService
            notification_service = NotificationService()
        self.notification_service = notification_service

    @transaction.atomic
    def record_payment(self, landlord, data: dict) -> Payment:
        """
        Records a payment against a rent schedule.

        Expected data keys:
          rent_schedule_id, amount, payment_date,
          payment_method, transaction_reference (optional), notes (optional)
        """
        schedule = self._get_schedule_for_landlord(
            landlord, str(data['rent_schedule_id'])
        )

        payment = Payment.objects.create(
            rent_schedule=schedule,
            amount=data['amount'],
            payment_date=data.get('payment_date', timezone.now().date()),
            payment_method=data['payment_method'],
            transaction_reference=data.get('transaction_reference', ''),
            notes=data.get('notes', ''),
            recorded_by=landlord.user,
        )

        # Update schedule — may raise domain exception
        schedule.mark_paid(data['amount'])

        # Trigger notification if fully paid
        if schedule.status == RentSchedule.Status.PAID:
            try:
                self.notification_service.send_payment_confirmation(
                    tenant=schedule.lease.tenant,
                    rent_schedule=schedule,
                    payment=payment,
                )
            except Exception:
                # Notification failure must never roll back the payment
                pass

        return payment

    @transaction.atomic
    def confirm_submission(self, landlord, submission_id: str, landlord_notes: str = ''):
        submission = self._get_submission_for_landlord(landlord, submission_id)

        if submission.status != PaymentSubmission.Status.PENDING:
            raise UnauthorizedAccessException(
                f"PaymentSubmission {submission_id} is not pending confirmation."
            )

        payment = self.record_payment(
            landlord,
            {
                'rent_schedule_id': submission.suggested_rent_schedule_id,
                'amount': submission.parsed_amount,
                'payment_date': timezone.now().date(),
                'payment_method': submission.payment_method,
                'transaction_reference': submission.transaction_reference,
                'notes': (
                    landlord_notes.strip()
                    or f"Confirmed from tenant-submitted message: {submission.raw_message[:160]}"
                ),
            },
        )

        submission.payment = payment
        submission.status = PaymentSubmission.Status.CONFIRMED
        submission.landlord_notes = landlord_notes
        submission.confirmed_at = timezone.now()
        submission.save(
            update_fields=[
                'payment',
                'status',
                'landlord_notes',
                'confirmed_at',
                'updated_at',
            ]
        )
        return submission

    @transaction.atomic
    def reject_submission(self, landlord, submission_id: str, landlord_notes: str = ''):
        submission = self._get_submission_for_landlord(landlord, submission_id)

        if submission.status != PaymentSubmission.Status.PENDING:
            raise UnauthorizedAccessException(
                f"PaymentSubmission {submission_id} is not pending review."
            )

        submission.status = PaymentSubmission.Status.REJECTED
        submission.landlord_notes = landlord_notes
        submission.rejected_at = timezone.now()
        submission.save(
            update_fields=['status', 'landlord_notes', 'rejected_at', 'updated_at']
        )
        return submission

    @staticmethod
    def _get_schedule_for_landlord(landlord, schedule_id: str) -> RentSchedule:
        try:
            return RentSchedule.objects.select_for_update().get(
                id=schedule_id,
                lease__unit__property__landlord=landlord
            )
        except RentSchedule.DoesNotExist:
            raise UnauthorizedAccessException(
                f"RentSchedule {schedule_id} not found or access denied."
            )

    @staticmethod
    def _get_submission_for_landlord(landlord, submission_id: str) -> PaymentSubmission:
        try:
            return PaymentSubmission.objects.select_for_update(
                of=('self',)
            ).select_related(
                'tenant',
                'suggested_rent_schedule',
                'suggested_rent_schedule__lease__unit__property',
            ).get(
                id=submission_id,
                tenant__landlord=landlord,
            )
        except PaymentSubmission.DoesNotExist:
            raise UnauthorizedAccessException(
                f"PaymentSubmission {submission_id} not found or access denied."
            )


class RentScheduleService:
    """Handles rent schedule queries and bulk status updates."""

    @staticmethod
    def get_schedules_for_month(landlord, month: int, year: int):
        return RentSchedule.objects.filter(
            lease__unit__property__landlord=landlord,
            period_month=month,
            period_year=year,
        ).select_related(
            'lease__tenant', 'lease__unit', 'lease__unit__property'
        ).prefetch_related('payments')

    @staticmethod
    def mark_overdue_schedules() -> int:
        """
        Called by a Celery periodic task daily.
        Marks PENDING schedules with passed due dates as LATE.
        Returns count of updated schedules.
        """
        today = timezone.now().date()
        updated = RentSchedule.objects.filter(
            status=RentSchedule.Status.PENDING,
            due_date__lt=today
        ).update(status=RentSchedule.Status.LATE)
        return updated
