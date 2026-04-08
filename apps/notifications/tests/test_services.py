"""
Tests for NotificationService and providers.
"""
from django.test import TestCase
from unittest.mock import MagicMock, patch
from apps.notifications.providers.base import NotificationMessage, NotificationResult
from apps.notifications.providers.whatsapp_stub import StubWhatsAppProvider


class TestStubWhatsAppProvider(TestCase):

    def test_send_returns_success(self):
        provider = StubWhatsAppProvider()
        msg = NotificationMessage(
            recipient_phone='260977123456',
            message_body='Hello, your rent is due.',
            notification_type='REMINDER_DUE',
        )
        result = provider.send(msg)
        self.assertTrue(result.success)
        self.assertIsNotNone(result.provider_reference)

    def test_send_includes_phone_in_reference(self):
        provider = StubWhatsAppProvider()
        msg = NotificationMessage(
            recipient_phone='260977123456',
            message_body='Payment confirmed.',
            notification_type='PAYMENT_CONFIRMED',
        )
        result = provider.send(msg)
        self.assertIn('260977123456', result.provider_reference)


class TestMessageTemplates(TestCase):

    def test_rent_due_reminder_contains_tenant_name(self):
        from apps.notifications.services import MessageTemplates
        msg = MessageTemplates.rent_due_reminder(
            tenant_name='Alice Banda',
            amount='1500.00',
            due_date='01 April 2026',
            property_name='Sunset Flats',
        )
        self.assertIn('Alice Banda', msg)
        self.assertIn('1500.00', msg)

    def test_payment_confirmation_contains_reference(self):
        from apps.notifications.services import MessageTemplates
        msg = MessageTemplates.payment_confirmation(
            tenant_name='Bob Mwale',
            amount='2000.00',
            reference='TXN99887',
            period='3/2026',
        )
        self.assertIn('TXN99887', msg)
        self.assertIn('Bob Mwale', msg)
