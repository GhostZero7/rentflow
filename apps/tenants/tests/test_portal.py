from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from apps.payments.models import PaymentSubmission, RentSchedule
from apps.properties.models import Property, Unit
from apps.tenants.auth import TenantAuthService
from apps.tenants.models import Lease, Tenant, TenantComplaint
from apps.users.models import Landlord

User = get_user_model()


class TenantPortalTestDataMixin:
    def create_tenant_context(self):
        user = User.objects.create_user(
            username='landlord-portal',
            password='supersecret123',
        )
        landlord = Landlord.objects.create(
            user=user,
            phone_number='+260977123456',
            business_name='Portal Rentals',
        )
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
            base_rent_amount=Decimal('3200.00'),
        )
        tenant = Tenant.objects.create(
            landlord=landlord,
            full_name='Alice Banda',
            phone_number='0977000111',
            is_active=True,
        )
        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount=Decimal('3200.00'),
            start_date=date(2026, 4, 1),
            end_date=date(2027, 3, 31),
            status=Lease.Status.ACTIVE,
            payment_day=5,
            deposit_amount=Decimal('0.00'),
        )
        RentSchedule.objects.create(
            lease=lease,
            due_date=date(2026, 4, 5),
            amount_due=Decimal('3200.00'),
            amount_paid=Decimal('0.00'),
            status=RentSchedule.Status.PENDING,
            period_month=4,
            period_year=2026,
        )
        return tenant


@override_settings(NOTIFICATION_PROVIDER='stub')
class TestTenantAuthService(TestCase, TenantPortalTestDataMixin):
    @patch('apps.tenants.auth.TenantAuthService._generate_code', return_value='123456')
    def test_request_and_verify_login_code(self, _mock_code):
        tenant = self.create_tenant_context()
        service = TenantAuthService()

        requested_tenant = service.request_login_code('0977000111')
        verified_tenant = service.verify_login_code('0977000111', '123456')

        self.assertEqual(requested_tenant.id, tenant.id)
        self.assertEqual(verified_tenant.id, tenant.id)
        tenant.refresh_from_db()
        self.assertIsNotNone(tenant.phone_verified_at)
        self.assertEqual(tenant.normalized_phone_number, '+260977000111')


@override_settings(NOTIFICATION_PROVIDER='stub')
class TestTenantPortalViews(TestCase, TenantPortalTestDataMixin):
    def setUp(self):
        self.client = Client()
        self.tenant = self.create_tenant_context()

    def test_dashboard_requires_tenant_session(self):
        response = self.client.get(reverse('tenant_portal_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('tenant_portal_login'), response.url)

    def test_can_create_complaint_with_image(self):
        session = self.client.session
        session[TenantAuthService.SESSION_KEY] = str(self.tenant.id)
        session.save()

        image = SimpleUploadedFile(
            'leak.jpg',
            b'fake-image-bytes',
            content_type='image/jpeg',
        )

        response = self.client.post(
            reverse('tenant_complaint_create'),
            {
                'title': 'Kitchen leak',
                'description': 'The sink has been leaking since yesterday evening.',
                'image': image,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(TenantComplaint.objects.filter(tenant=self.tenant, title='Kitchen leak').exists())

    def test_magic_link_logs_tenant_in_and_redirects_to_payment_submission(self):
        token = TenantAuthService().generate_magic_link_token(self.tenant)

        response = self.client.get(
            reverse('tenant_magic_link', args=[token]) + '?next=payment'
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('tenant_payment_submission_create'))
        session = self.client.session
        self.assertEqual(session.get(TenantAuthService.SESSION_KEY), str(self.tenant.id))

    def test_can_submit_payment_confirmation_message(self):
        session = self.client.session
        session[TenantAuthService.SESSION_KEY] = str(self.tenant.id)
        session.save()

        response = self.client.post(
            reverse('tenant_payment_submission_create'),
            {
                'sms_text': (
                    'You have received K3,200.00 from +260977000111. '
                    'Transaction ID: TENANTPAY123'
                ),
            },
        )

        self.assertEqual(response.status_code, 302)
        submission = PaymentSubmission.objects.get(
            tenant=self.tenant,
            transaction_reference='TENANTPAY123',
        )
        self.assertEqual(submission.status, PaymentSubmission.Status.PENDING)
        self.assertEqual(str(submission.parsed_amount), '3200.00')
