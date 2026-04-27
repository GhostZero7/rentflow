from decimal import Decimal
from datetime import date

from django.contrib.auth import get_user_model
from django.test import Client
from django.test import TestCase
from django.urls import reverse

from apps.payments.mobile_money import MobileMoneyParser
from apps.payments.models import Payment, PaymentSubmission, RentSchedule
from apps.payments.services import PaymentService
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease, Tenant
from apps.users.models import Landlord
from core.exceptions import (
    DuplicateMobileMoneyTransactionException,
    MobileMoneyMatchException,
)

User = get_user_model()


class MobileMoneyTestDataMixin:
    def create_landlord_context(self):
        user = User.objects.create_user(
            username='landlord-mobile',
            password='supersecret123',
            first_name='Mobile',
            last_name='Landlord',
        )
        landlord = Landlord.objects.create(
            user=user,
            phone_number='+260977123456',
            business_name='MoMo Rentals',
        )
        property_obj = Property.objects.create(
            landlord=landlord,
            name='Sunset Apartments',
            address='Plot 123, Sunset Road',
            city='Lusaka',
            country='Zambia',
        )
        unit = Unit.objects.create(
            property=property_obj,
            unit_number='A1',
            unit_type=Unit.UnitType.FLAT,
            status=Unit.Status.OCCUPIED,
            base_rent_amount=Decimal('2500.00'),
        )
        tenant = Tenant.objects.create(
            landlord=landlord,
            full_name='John Mwansa',
            phone_number='0977123456',
            is_active=True,
        )
        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount=Decimal('2500.00'),
            start_date=date(2026, 4, 1),
            end_date=date(2027, 3, 31),
            status=Lease.Status.ACTIVE,
            payment_day=5,
            deposit_amount=Decimal('0.00'),
        )
        schedule = RentSchedule.objects.create(
            lease=lease,
            due_date=date(2026, 4, 5),
            amount_due=Decimal('2500.00'),
            amount_paid=Decimal('0.00'),
            status=RentSchedule.Status.PENDING,
            period_month=4,
            period_year=2026,
        )
        return landlord, tenant, schedule


class TestMobileMoneyParser(TestCase, MobileMoneyTestDataMixin):
    def test_parses_airtel_sender_confirmation_message(self):
        parser = MobileMoneyParser()

        parsed = parser.parse(
            (
                'Money sent to GETRUDE MUWOWO on 770667479.Amount ZMW 165.00. '
                'Your bal is ZMW 400.77.TID: PP260426.1400.L64832.'
            )
        )

        self.assertEqual(parsed.provider, 'Airtel Money')
        self.assertEqual(parsed.amount, Decimal('165.00'))
        self.assertEqual(parsed.transaction_reference, 'PP260426.1400.L64832')
        self.assertEqual(parsed.sender_phone, '')

    def test_parses_mtn_sender_confirmation_message(self):
        parser = MobileMoneyParser()

        parsed = parser.parse(
            (
                'You have transferred 5.00 ZMW to JONATHAN KUNDA (260760452205) '
                'from your mobile money account 77939945 at 2026-04-24 13:14:33. '
                'Your new balance: 9.78 ZMW. Message from sender: 234. '
                'Message to receiver: 234. Financial Transaction ID: 9300585420.'
            )
        )

        self.assertEqual(parsed.provider, 'MTN MoMo')
        self.assertEqual(parsed.amount, Decimal('5.00'))
        self.assertEqual(parsed.transaction_reference, '9300585420')
        self.assertEqual(parsed.sender_phone, '')

    def test_records_payment_from_mtn_sms(self):
        landlord, tenant, schedule = self.create_landlord_context()
        parser = MobileMoneyParser()

        result = parser.record_sms_payment(
            landlord,
            (
                'You have received K2,500.00 from +260977123456. '
                'Transaction ID: MP123456789'
            ),
        )

        payment = result['payment']
        schedule.refresh_from_db()

        self.assertEqual(result['tenant'].id, tenant.id)
        self.assertEqual(result['parsed'].provider, 'MTN MoMo')
        self.assertEqual(payment.amount, Decimal('2500.00'))
        self.assertEqual(payment.payment_method, Payment.Method.MTN_MOMO)
        self.assertEqual(payment.transaction_reference, 'MP123456789')
        self.assertEqual(schedule.status, RentSchedule.Status.PAID)

    def test_raises_if_transaction_reference_already_exists(self):
        landlord, _, schedule = self.create_landlord_context()
        Payment.objects.create(
            rent_schedule=schedule,
            amount=Decimal('2500.00'),
            payment_date=date(2026, 4, 5),
            payment_method=Payment.Method.MTN_MOMO,
            transaction_reference='MP123456789',
            recorded_by=landlord.user,
        )

        parser = MobileMoneyParser()

        with self.assertRaises(DuplicateMobileMoneyTransactionException):
            parser.record_sms_payment(
                landlord,
                (
                    'You have received K2,500.00 from +260977123456. '
                    'Transaction ID: MP123456789'
                ),
            )

    def test_raises_if_sender_phone_does_not_match_tenant(self):
        landlord, _, _ = self.create_landlord_context()
        parser = MobileMoneyParser()

        with self.assertRaises(MobileMoneyMatchException):
            parser.record_sms_payment(
                landlord,
                (
                    'You have received K2,500.00 from +260966999888. '
                    'Transaction ID: MP999888777'
                ),
            )

    def test_creates_pending_submission_without_recording_payment(self):
        _, tenant, schedule = self.create_landlord_context()
        parser = MobileMoneyParser()

        result = parser.create_payment_submission(
            tenant,
            (
                'You have received K2,500.00 from +260977123456. '
                'Transaction ID: MPPENDING001'
            ),
        )

        submission = result['submission']
        schedule.refresh_from_db()

        self.assertEqual(submission.status, PaymentSubmission.Status.PENDING)
        self.assertEqual(submission.suggested_rent_schedule_id, schedule.id)
        self.assertEqual(schedule.status, RentSchedule.Status.PENDING)
        self.assertFalse(Payment.objects.filter(transaction_reference='MPPENDING001').exists())

    def test_creates_submission_from_airtel_sender_confirmation_message(self):
        _, tenant, schedule = self.create_landlord_context()
        parser = MobileMoneyParser()

        result = parser.create_payment_submission(
            tenant,
            (
                'Money sent to GETRUDE MUWOWO on 770667479.Amount ZMW 165.00. '
                'Your bal is ZMW 400.77.TID: PP260426.1400.L64832.'
            ),
        )

        submission = result['submission']
        schedule.refresh_from_db()

        self.assertEqual(submission.status, PaymentSubmission.Status.PENDING)
        self.assertEqual(submission.payment_method, Payment.Method.AIRTEL_MONEY)
        self.assertEqual(submission.transaction_reference, 'PP260426.1400.L64832')
        self.assertEqual(schedule.status, RentSchedule.Status.PENDING)


class TestPaymentSubmissionConfirmation(TestCase, MobileMoneyTestDataMixin):
    def test_landlord_confirmation_records_the_payment(self):
        landlord, tenant, schedule = self.create_landlord_context()
        submission = MobileMoneyParser().create_payment_submission(
            tenant,
            (
                'You have received K2,500.00 from +260977123456. '
                'Transaction ID: MPCONFIRM001'
            ),
        )['submission']

        confirmed_submission = PaymentService().confirm_submission(
            landlord,
            str(submission.id),
            landlord_notes='Verified against MTN statement.',
        )

        schedule.refresh_from_db()
        self.assertEqual(confirmed_submission.status, PaymentSubmission.Status.CONFIRMED)
        self.assertIsNotNone(confirmed_submission.payment)
        self.assertEqual(schedule.status, RentSchedule.Status.PAID)

    def test_landlord_can_confirm_submission_from_review_view(self):
        landlord, tenant, schedule = self.create_landlord_context()
        submission = MobileMoneyParser().create_payment_submission(
            tenant,
            (
                'You have received K2,500.00 from +260977123456. '
                'Transaction ID: MPVIEW001'
            ),
        )['submission']
        client = Client()
        client.force_login(landlord.user)

        response = client.post(
            reverse('confirm_payment_submission', args=[submission.id]),
            {'landlord_notes': 'Confirmed in landlord wallet.'},
        )

        submission.refresh_from_db()
        schedule.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(submission.status, PaymentSubmission.Status.CONFIRMED)
        self.assertEqual(schedule.status, RentSchedule.Status.PAID)
