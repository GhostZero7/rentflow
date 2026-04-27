import json
import logging
from urllib import error, parse, request

from .base import AbstractNotificationProvider, NotificationMessage, NotificationResult

logger = logging.getLogger(__name__)


class StubWhatsAppProvider(AbstractNotificationProvider):
    """
    Stub provider for development and testing.
    Logs messages to console instead of sending them.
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
    Minimal Meta WhatsApp Cloud API text sender.
    Uses direct HTTP so the app works without adding a new dependency.
    """

    def __init__(self, access_token: str, phone_number_id: str):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.api_base_url = (
            f"https://graph.facebook.com/v18.0/{phone_number_id}/messages"
        )

    def send(self, message: NotificationMessage) -> NotificationResult:
        if not self.access_token or not self.phone_number_id:
            return NotificationResult(
                success=False,
                error_message=(
                    "WhatsApp Cloud API is not configured. "
                    "Set WHATSAPP_ACCESS_TOKEN and WHATSAPP_PHONE_NUMBER_ID."
                ),
            )

        payload = json.dumps(
            {
                "messaging_product": "whatsapp",
                "to": self._normalize_phone(message.recipient_phone),
                "type": "text",
                "text": {"body": message.message_body},
            }
        ).encode("utf-8")
        req = request.Request(
            self.api_base_url,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=20) as response:
                body = json.loads(response.read().decode("utf-8"))
            provider_reference = (
                body.get("messages", [{}])[0].get("id")
                or body.get("contacts", [{}])[0].get("wa_id")
                or ""
            )
            return NotificationResult(
                success=True,
                provider_reference=provider_reference,
            )
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            return NotificationResult(
                success=False,
                error_message=f"WhatsApp API error: {detail or exc.reason}",
            )
        except Exception as exc:
            return NotificationResult(success=False, error_message=str(exc))

    @staticmethod
    def _normalize_phone(phone: str) -> str:
        digits = "".join(ch for ch in (phone or "") if ch.isdigit())
        if digits.startswith("0") and len(digits) == 10:
            return f"260{digits[1:]}"
        return digits


class AfricasTalkingSMSProvider(AbstractNotificationProvider):
    """
    Minimal Africa's Talking SMS sender.
    """

    def __init__(self, api_key: str, username: str, sender_id: str = None):
        self.api_key = api_key
        self.username = username
        self.sender_id = sender_id
        self.api_base_url = "https://api.africastalking.com/version1/messaging"

    def send(self, message: NotificationMessage) -> NotificationResult:
        if not self.api_key or not self.username:
            return NotificationResult(
                success=False,
                error_message="Africa's Talking SMS is not configured.",
            )

        payload = {
            "username": self.username,
            "to": message.recipient_phone,
            "message": message.message_body,
        }
        if self.sender_id:
            payload["from"] = self.sender_id

        req = request.Request(
            self.api_base_url,
            data=parse.urlencode(payload).encode("utf-8"),
            headers={
                "apiKey": self.api_key,
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=20) as response:
                body = json.loads(response.read().decode("utf-8"))
            recipients = body.get("SMSMessageData", {}).get("Recipients", [])
            first = recipients[0] if recipients else {}
            if first.get("status", "").lower().startswith("success"):
                return NotificationResult(
                    success=True,
                    provider_reference=first.get("messageId") or first.get("status"),
                )
            return NotificationResult(
                success=False,
                error_message=first.get("status") or "Unknown SMS delivery failure.",
            )
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            return NotificationResult(
                success=False,
                error_message=f"Africa's Talking API error: {detail or exc.reason}",
            )
        except Exception as exc:
            return NotificationResult(success=False, error_message=str(exc))
