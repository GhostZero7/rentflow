import logging
from .base import AbstractNotificationProvider, NotificationMessage, NotificationResult

logger = logging.getLogger(__name__)


class StubWhatsAppProvider(AbstractNotificationProvider):
    """
    Stub provider for development and testing.
    Logs messages to console instead of sending them.

    REPLACE WITH: WhatsAppBusinessCloudProvider in production.
    """

    def send(self, message: NotificationMessage) -> NotificationResult:
        logger.info(
            "[STUB WhatsApp] TO=%s | TYPE=%s | MSG=%s",
            message.recipient_phone,
            message.notification_type,
            message.message_body,
        )
        return NotificationResult(
            success=True,
            provider_reference=f"STUB-{message.recipient_phone}-{message.notification_type}",
        )


class WhatsAppBusinessCloudProvider(AbstractNotificationProvider):
    """
    Production skeleton for Meta WhatsApp Business Cloud API.

    To activate:
      1. Set WHATSAPP_ACCESS_TOKEN and WHATSAPP_PHONE_NUMBER_ID in .env
      2. Create approved message templates in Meta Business Suite
      3. Implement send() below using the requests library
      4. Set NOTIFICATION_PROVIDER=whatsapp in .env

    Docs: https://developers.facebook.com/docs/whatsapp/cloud-api/messages
    """

    def __init__(self, access_token: str, phone_number_id: str):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.api_base_url = (
            f"https://graph.facebook.com/v18.0/{phone_number_id}/messages"
        )

    def send(self, message: NotificationMessage) -> NotificationResult:
        """
        Send a pre-approved WhatsApp template message.

        Template parameter mapping:
          REMINDER_DUE      → template: "rent_due_reminder_v1"
          REMINDER_LATE     → template: "rent_late_reminder_v1"
          PAYMENT_CONFIRMED → template: "payment_confirmation_v1"
        """
        # TODO: Implement real HTTP call
        # import requests
        # headers = {
        #     "Authorization": f"Bearer {self.access_token}",
        #     "Content-Type": "application/json",
        # }
        # payload = {
        #     "messaging_product": "whatsapp",
        #     "to": message.recipient_phone,
        #     "type": "text",
        #     "text": {"body": message.message_body},
        # }
        # response = requests.post(self.api_base_url, json=payload, headers=headers)
        # if response.ok:
        #     return NotificationResult(
        #         success=True,
        #         provider_reference=response.json().get("messages", [{}])[0].get("id")
        #     )
        # return NotificationResult(success=False, error_message=response.text)

        raise NotImplementedError(
            "WhatsAppBusinessCloudProvider is not yet connected. "
            "Configure WHATSAPP_ACCESS_TOKEN and WHATSAPP_PHONE_NUMBER_ID in .env"
        )


class AfricasTalkingSMSProvider(AbstractNotificationProvider):
    """
    Production skeleton for Africa's Talking SMS API.
    Covers Zambia, Kenya, Uganda, Tanzania, Nigeria, Ghana and more.

    To activate:
      1. Register at africastalking.com
      2. Set AT_API_KEY and AT_USERNAME in .env
      3. pip install africastalking
      4. Implement send() below
    """

    def __init__(self, api_key: str, username: str, sender_id: str = None):
        self.api_key = api_key
        self.username = username
        self.sender_id = sender_id

    def send(self, message: NotificationMessage) -> NotificationResult:
        # TODO: Implement Africa's Talking SMS
        # import africastalking
        # africastalking.initialize(self.username, self.api_key)
        # sms = africastalking.SMS
        # response = sms.send(message.message_body, [message.recipient_phone])
        # ...
        raise NotImplementedError("AfricasTalkingSMSProvider not yet connected.")
