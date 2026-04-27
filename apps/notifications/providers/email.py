from django.conf import settings
from django.core.mail import EmailMultiAlternatives

from .base import AbstractNotificationProvider, NotificationMessage, NotificationResult


class DjangoEmailProvider(AbstractNotificationProvider):
    """
    Sends notifications through Django's configured email backend.
    """

    def __init__(self, from_email: str = ''):
        self.from_email = from_email or getattr(settings, 'DEFAULT_FROM_EMAIL', '')

    def send(self, message: NotificationMessage) -> NotificationResult:
        if not message.recipient_email:
            return NotificationResult(
                success=False,
                error_message='Tenant email address is missing.',
            )

        try:
            email = EmailMultiAlternatives(
                subject=message.subject or 'RentFlow Notification',
                body=message.message_body,
                from_email=self.from_email,
                to=[message.recipient_email],
            )
            sent_count = email.send(fail_silently=False)
            if sent_count < 1:
                return NotificationResult(
                    success=False,
                    error_message='Email backend reported no messages sent.',
                )
            return NotificationResult(
                success=True,
                provider_reference=f'EMAIL-{message.recipient_email}',
            )
        except Exception as exc:
            return NotificationResult(success=False, error_message=str(exc))
