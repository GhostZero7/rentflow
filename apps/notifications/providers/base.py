from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class NotificationMessage:
    """Value object representing a message to be delivered."""
    message_body: str
    notification_type: str
    recipient_phone: str = ''
    recipient_email: str = ''
    subject: str = ''
    metadata: Optional[dict] = field(default_factory=dict)


@dataclass
class NotificationResult:
    """Value object representing delivery outcome."""
    success: bool
    provider_reference: Optional[str] = None
    error_message: Optional[str] = None


class AbstractNotificationProvider(ABC):
    """
    Interface for all notification delivery providers.

    To add a new provider (WhatsApp Business API, Africa's Talking SMS, etc.),
    subclass this and implement send(). The NotificationService depends on this
    abstraction — not on concrete implementations.

    This is the Dependency Inversion Principle in action:
      High-level policy (NotificationService) does not depend on
      low-level detail (which messaging platform is used).
    """

    @abstractmethod
    def send(self, message: NotificationMessage) -> NotificationResult:
        """
        Deliver the message to the recipient.
        Must return NotificationResult — never raise uncaught exceptions.
        """
        raise NotImplementedError
