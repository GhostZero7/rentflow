import logging
from django.conf import settings

from .models import Notification
from .providers.base import AbstractNotificationProvider, NotificationMessage

logger = logging.getLogger(__name__)


def get_default_provider() -> AbstractNotificationProvider:
    """
    Provider factory — reads NOTIFICATION_PROVIDER from settings.
    Swap providers by changing the env variable, no code changes needed.
    """
    provider_name = getattr(settings, 'NOTIFICATION_PROVIDER', 'stub')

    if provider_name == 'whatsapp':
        from .providers.whatsapp_stub import WhatsAppBusinessCloudProvider
        return WhatsAppBusinessCloudProvider(
            access_token=settings.WHATSAPP_ACCESS_TOKEN,
            phone_number_id=settings.WHATSAPP_PHONE_NUMBER_ID,
        )
    elif provider_name == 'sms':
        from .providers.whatsapp_stub import AfricasTalkingSMSProvider
        return AfricasTalkingSMSProvider(
            api_key=getattr(settings, 'AT_API_KEY', ''),
            username=getattr(settings, 'AT_USERNAME', ''),
        )
    else:
        from .providers.whatsapp_stub import StubWhatsAppProvider
        return StubWhatsAppProvider()


class MessageTemplates:
    """Central location for all notification message templates."""

    @staticmethod
    def rent_due_reminder(tenant_name: str, amount: str, due_date: str,
                          property_name: str, currency: str = 'ZMW') -> str:
        return (
            f"Hello {tenant_name}, this is a friendly reminder that your rent of "
            f"{currency} {amount} for {property_name} is due on {due_date}. "
            f"Please pay via MTN MoMo, Airtel Money, or Zamtel. Thank you! 🏠"
        )

    @staticmethod
    def late_payment_reminder(tenant_name: str, amount: str,
                               property_name: str, currency: str = 'ZMW') -> str:
        return (
            f"Hello {tenant_name}, your rent payment of {currency} {amount} "
            f"for {property_name} is now overdue. "
            f"Please arrange payment as soon as possible or contact your landlord. "
            f"Thank you."
        )

    @staticmethod
    def payment_confirmation(tenant_name: str, amount: str, reference: str,
                              period: str, currency: str = 'ZMW') -> str:
        return (
            f"Hello {tenant_name}, we have received your rent payment of "
            f"{currency} {amount} for {period}. "
            f"Reference: {reference}. Thank you! ✅"
        )


class NotificationService:
    """
    Orchestrates notification creation and dispatch.
    Depends on AbstractNotificationProvider — fully swappable via DI.
    """

    def __init__(self, provider: AbstractNotificationProvider = None):
        self.provider = provider or get_default_provider()

    def send_payment_confirmation(self, tenant, rent_schedule, payment):
        currency = tenant.landlord.currency
        message_body = MessageTemplates.payment_confirmation(
            tenant_name=tenant.full_name,
            amount=str(payment.amount),
            reference=payment.transaction_reference or str(payment.id)[:8].upper(),
            period=f"{rent_schedule.period_month}/{rent_schedule.period_year}",
            currency=currency,
        )
        self._create_and_dispatch(
            tenant=tenant,
            rent_schedule=rent_schedule,
            notification_type=Notification.Type.PAYMENT_CONFIRMED,
            message_body=message_body,
        )

    def send_rent_due_reminder(self, tenant, rent_schedule):
        currency = tenant.landlord.currency
        message_body = MessageTemplates.rent_due_reminder(
            tenant_name=tenant.full_name,
            amount=str(rent_schedule.amount_due),
            due_date=rent_schedule.due_date.strftime('%d %B %Y'),
            property_name=rent_schedule.lease.unit.property.name,
            currency=currency,
        )
        self._create_and_dispatch(
            tenant=tenant,
            rent_schedule=rent_schedule,
            notification_type=Notification.Type.REMINDER_DUE,
            message_body=message_body,
        )

    def send_late_payment_reminder(self, tenant, rent_schedule):
        currency = tenant.landlord.currency
        message_body = MessageTemplates.late_payment_reminder(
            tenant_name=tenant.full_name,
            amount=str(rent_schedule.outstanding_balance()),
            property_name=rent_schedule.lease.unit.property.name,
            currency=currency,
        )
        self._create_and_dispatch(
            tenant=tenant,
            rent_schedule=rent_schedule,
            notification_type=Notification.Type.REMINDER_LATE,
            message_body=message_body,
        )

    def _create_and_dispatch(self, tenant, rent_schedule,
                              notification_type: str, message_body: str):
        """Creates a Notification record, dispatches via provider, updates status."""
        notification = Notification.objects.create(
            tenant=tenant,
            rent_schedule=rent_schedule,
            notification_type=notification_type,
            channel=Notification.Channel.WHATSAPP,
            message=message_body,
            status=Notification.Status.PENDING,
        )

        msg = NotificationMessage(
            recipient_phone=tenant.phone_number,
            message_body=message_body,
            notification_type=notification_type,
        )

        try:
            result = self.provider.send(msg)
            if result.success:
                notification.mark_sent()
            else:
                notification.mark_failed(reason=result.error_message or 'Unknown error')
        except Exception as exc:
            logger.exception("Notification dispatch failed for tenant %s: %s", tenant.id, exc)
            notification.mark_failed(reason=str(exc))
