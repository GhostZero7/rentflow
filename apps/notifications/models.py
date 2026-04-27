from django.db import models
from core.models import BaseModel


class Notification(BaseModel):
    """
    Outbound communication record.
    Decoupled from delivery — the provider handles actual sending.
    Status reflects delivery outcome, not just creation.
    """

    class Type(models.TextChoices):
        REMINDER_DUE = 'REMINDER_DUE', 'Rent Due Reminder'
        REMINDER_LATE = 'REMINDER_LATE', 'Late Payment Reminder'
        PAYMENT_CONFIRMED = 'PAYMENT_CONFIRMED', 'Payment Confirmed'

    class Channel(models.TextChoices):
        WHATSAPP = 'WHATSAPP', 'WhatsApp'
        SMS = 'SMS', 'SMS'
        EMAIL = 'EMAIL', 'Email'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SENT = 'SENT', 'Sent'
        FAILED = 'FAILED', 'Failed'

    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    rent_schedule = models.ForeignKey(
        'payments.RentSchedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    notification_type = models.CharField(max_length=30, choices=Type.choices)
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices,
        default=Channel.WHATSAPP
    )
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    provider_reference = models.CharField(max_length=255, blank=True)
    failure_reason = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'notifications_notification'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} → {self.tenant.full_name} [{self.status}]"

    def mark_sent(self, provider_reference: str = ''):
        from django.utils import timezone
        self.status = self.Status.SENT
        if provider_reference:
            self.provider_reference = provider_reference
        self.sent_at = timezone.now()
        update_fields = ['status', 'sent_at']
        if provider_reference:
            update_fields.append('provider_reference')
        self.save(update_fields=update_fields)

    def mark_failed(self, reason: str = ''):
        self.status = self.Status.FAILED
        self.failure_reason = reason
        self.save(update_fields=['status', 'failure_reason'])
