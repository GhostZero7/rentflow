import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def send_due_reminders_task(self):
    """
    Celery periodic task — runs daily at 08:00.
    Sends rent due reminders to tenants whose payment is due in 3 days.
    """
    from datetime import timedelta
    from django.utils import timezone
    from apps.payments.models import RentSchedule
    from apps.notifications.services import NotificationService

    target_date = timezone.now().date() + timedelta(days=3)
    schedules = RentSchedule.objects.filter(
        due_date=target_date,
        status=RentSchedule.Status.PENDING,
    ).select_related('lease__tenant__landlord', 'lease__unit__property')

    service = NotificationService()
    sent_count = 0
    failed_count = 0

    for schedule in schedules:
        try:
            service.send_rent_due_reminder(schedule.lease.tenant, schedule)
            sent_count += 1
        except Exception as exc:
            failed_count += 1
            logger.error(
                "Failed to send due reminder for schedule %s: %s",
                schedule.id, exc
            )

    logger.info(
        "Due reminders: sent=%d, failed=%d, target_date=%s",
        sent_count, failed_count, target_date
    )
    return {'sent': sent_count, 'failed': failed_count, 'target_date': str(target_date)}


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def mark_overdue_and_notify_task(self):
    """
    Celery periodic task — runs daily at 09:00.
    1. Marks all PENDING schedules past their due date as LATE.
    2. Sends late payment reminders for newly late schedules.
    """
    from apps.payments.services import RentScheduleService
    from apps.payments.models import RentSchedule
    from apps.notifications.services import NotificationService

    # Step 1: Mark overdue
    updated_count = RentScheduleService.mark_overdue_schedules()
    logger.info("Marked %d schedules as LATE", updated_count)

    # Step 2: Send reminders for LATE schedules that haven't had a late reminder sent
    late_schedules = RentSchedule.objects.filter(
        status=RentSchedule.Status.LATE,
    ).exclude(
        notifications__notification_type='REMINDER_LATE',
        notifications__status='SENT',
    ).select_related('lease__tenant__landlord', 'lease__unit__property')

    service = NotificationService()
    sent_count = 0
    failed_count = 0

    for schedule in late_schedules:
        try:
            service.send_late_payment_reminder(schedule.lease.tenant, schedule)
            sent_count += 1
        except Exception as exc:
            failed_count += 1
            logger.error(
                "Failed to send late reminder for schedule %s: %s",
                schedule.id, exc
            )

    logger.info("Late reminders: sent=%d, failed=%d", sent_count, failed_count)
    return {
        'marked_late': updated_count,
        'reminders_sent': sent_count,
        'reminders_failed': failed_count,
    }
