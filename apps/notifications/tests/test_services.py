"""
Tests for NotificationService and providers.
"""
import json
from datetime import date
from django.test import TestCase
from unittest.mock import MagicMock, patch
from apps.notifications.providers.base import NotificationMessage, NotificationResult
from apps.notifications.providers.whatsapp_stub import (
    AfricasTalkingSMSProvider,
    StubWhatsAppProvider,
    WhatsAppBusinessCloudProvider,
)
from apps.notifications.providers.email import DjangoEmailProvider
from apps.notifications.services import NotificationService
from apps.notifications.models import Notification
from apps.payments.models import Payment, RentSchedule
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease, Tenant
from apps.users.models import Landlord
from django.contrib.auth import get_user_model

User = get_user_model()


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


class TestLiveProviders(TestCase):

    @patch('apps.notifications.providers.whatsapp_stub.request.urlopen')
    def test_whatsapp_cloud_provider_posts_text_message(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"messages": [{"id": "wamid.123"}]}
        ).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        result = WhatsAppBusinessCloudProvider(
            access_token='token',
            phone_number_id='phone-id',
        ).send(
            NotificationMessage(
                recipient_phone='+260977123456',
                message_body='Rent reminder',
                notification_type='REMINDER_DUE',
            )
        )

        self.assertTrue(result.success)
        self.assertEqual(result.provider_reference, 'wamid.123')

    @patch('apps.notifications.providers.whatsapp_stub.request.urlopen')
    def test_africas_talking_provider_posts_sms(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {
                "SMSMessageData": {
                    "Recipients": [{"status": "Success", "messageId": "sms-123"}]
                }
            }
        ).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        result = AfricasTalkingSMSProvider(
            api_key='key',
            username='sandbox',
            sender_id='RentFlow',
        ).send(
            NotificationMessage(
                recipient_phone='+260977123456',
                message_body='Payment confirmed',
                notification_type='PAYMENT_CONFIRMED',
            )
        )

        self.assertTrue(result.success)
        self.assertEqual(result.provider_reference, 'sms-123')

    @patch('apps.notifications.providers.email.EmailMultiAlternatives')
    def test_email_provider_sends_email(self, mock_email_class):
        mock_email = MagicMock()
        mock_email.send.return_value = 1
        mock_email_class.return_value = mock_email

        result = DjangoEmailProvider(from_email='noreply@example.com').send(
            NotificationMessage(
                message_body='Your rent is due.',
                notification_type='REMINDER_DUE',
                recipient_email='tenant@example.com',
                subject='Rent reminder',
            )
        )

        self.assertTrue(result.success)
        self.assertEqual(result.provider_reference, 'EMAIL-tenant@example.com')


class TestNotificationService(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='notify-user', password='secret123')
        landlord = Landlord.objects.create(user=user, phone_number='+260977000111')
        property_obj = Property.objects.create(
            landlord=landlord,
            name='Palm Court',
            address='Plot 10',
            city='Lusaka',
            country='Zambia',
        )
        unit = Unit.objects.create(
            property=property_obj,
            unit_number='B2',
            unit_type=Unit.UnitType.FLAT,
            status=Unit.Status.OCCUPIED,
            base_rent_amount='3200.00',
        )
        tenant = Tenant.objects.create(
            landlord=landlord,
            full_name='Alice Banda',
            phone_number='0977000111',
            email='alice@example.com',
            is_active=True,
        )
        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount='3200.00',
            start_date=date(2026, 4, 1),
            status=Lease.Status.ACTIVE,
            payment_day=5,
            deposit_amount='0.00',
        )
        schedule = RentSchedule.objects.create(
            lease=lease,
            due_date=date(2026, 4, 5),
            amount_due='3200.00',
            amount_paid='0.00',
            status=RentSchedule.Status.PENDING,
            period_month=4,
            period_year=2026,
        )
        self.tenant = tenant
        self.schedule = schedule

    def test_notification_service_stores_provider_reference(self):
        provider = MagicMock()
        provider.send.return_value = NotificationResult(
            success=True,
            provider_reference='provider-123',
        )
        service = NotificationService(provider=provider)

        payment = Payment.objects.create(
            rent_schedule=self.schedule,
            amount='3200.00',
            payment_date=date(2026, 4, 5),
            payment_method=Payment.Method.MTN_MOMO,
            transaction_reference='TX123',
            recorded_by=self.tenant.landlord.user,
        )
        service.send_payment_confirmation(self.tenant, self.schedule, payment)

        notification = Notification.objects.latest('created_at')
        self.assertEqual(notification.provider_reference, 'provider-123')
        self.assertEqual(notification.status, Notification.Status.SENT)

    def test_email_provider_maps_to_email_channel(self):
        provider = MagicMock(spec=DjangoEmailProvider)
        provider.__class__.__name__ = 'DjangoEmailProvider'
        provider.send.return_value = NotificationResult(
            success=True,
            provider_reference='EMAIL-alice@example.com',
        )
        service = NotificationService(provider=provider)

        payment = Payment.objects.create(
            rent_schedule=self.schedule,
            amount='3200.00',
            payment_date=date(2026, 4, 5),
            payment_method=Payment.Method.MTN_MOMO,
            transaction_reference='TX999',
            recorded_by=self.tenant.landlord.user,
        )
        service.send_payment_confirmation(self.tenant, self.schedule, payment)

        notification = Notification.objects.latest('created_at')
        self.assertEqual(notification.channel, Notification.Channel.EMAIL)
