"""
Tests for LeaseService business rules.
"""
from django.test import TestCase
from unittest.mock import MagicMock, patch, PropertyMock
from decimal import Decimal
import datetime


class TestLeaseServiceBusinessRules(TestCase):

    def _make_landlord(self):
        landlord = MagicMock()
        landlord.id = 'landlord-uuid'
        return landlord

    def test_create_lease_raises_if_unit_occupied(self):
        from apps.tenants.services import LeaseService
        from core.exceptions import UnitAlreadyOccupiedException
        from apps.properties.models import Unit

        landlord = self._make_landlord()
        mock_unit = MagicMock(spec=Unit)
        mock_unit.is_vacant.return_value = False   # Already occupied

        mock_tenant = MagicMock()
        mock_tenant.is_active = True
        mock_tenant.leases.filter.return_value.exists.return_value = False

        with patch.object(LeaseService, '_get_unit_for_landlord', return_value=mock_unit), \
             patch.object(LeaseService, '_get_tenant_for_landlord', return_value=mock_tenant):

            with self.assertRaises(UnitAlreadyOccupiedException):
                LeaseService.create_lease(landlord, {
                    'unit_id': 'unit-uuid',
                    'tenant_id': 'tenant-uuid',
                    'rent_amount': Decimal('1500.00'),
                    'start_date': datetime.date.today(),
                })

    def test_create_lease_raises_if_tenant_inactive(self):
        from apps.tenants.services import LeaseService
        from core.exceptions import TenantNotActiveException
        from apps.properties.models import Unit

        landlord = self._make_landlord()
        mock_unit = MagicMock(spec=Unit)
        mock_unit.is_vacant.return_value = True

        mock_tenant = MagicMock()
        mock_tenant.is_active = False    # Inactive tenant
        mock_tenant.full_name = 'John Doe'

        with patch.object(LeaseService, '_get_unit_for_landlord', return_value=mock_unit), \
             patch.object(LeaseService, '_get_tenant_for_landlord', return_value=mock_tenant):

            with self.assertRaises(TenantNotActiveException):
                LeaseService.create_lease(landlord, {
                    'unit_id': 'unit-uuid',
                    'tenant_id': 'tenant-uuid',
                    'rent_amount': Decimal('1500.00'),
                    'start_date': datetime.date.today(),
                })

    def test_create_lease_raises_if_tenant_has_active_lease(self):
        from apps.tenants.services import LeaseService
        from core.exceptions import LeaseAlreadyActiveException
        from apps.properties.models import Unit

        landlord = self._make_landlord()
        mock_unit = MagicMock(spec=Unit)
        mock_unit.is_vacant.return_value = True

        mock_tenant = MagicMock()
        mock_tenant.is_active = True
        mock_tenant.full_name = 'Jane Doe'
        mock_tenant.leases.filter.return_value.exists.return_value = True  # Has active lease

        with patch.object(LeaseService, '_get_unit_for_landlord', return_value=mock_unit), \
             patch.object(LeaseService, '_get_tenant_for_landlord', return_value=mock_tenant):

            with self.assertRaises(LeaseAlreadyActiveException):
                LeaseService.create_lease(landlord, {
                    'unit_id': 'unit-uuid',
                    'tenant_id': 'tenant-uuid',
                    'rent_amount': Decimal('1500.00'),
                    'start_date': datetime.date.today(),
                })

    def test_create_lease_converts_string_dates_before_generating_schedules(self):
        from apps.tenants.services import LeaseService
        from apps.properties.models import Unit
        from apps.tenants.models import Lease

        landlord = self._make_landlord()
        mock_unit = MagicMock(spec=Unit)
        mock_unit.is_vacant.return_value = True

        mock_tenant = MagicMock()
        mock_tenant.is_active = True
        mock_tenant.full_name = 'Alice Banda'
        mock_tenant.leases.filter.return_value.exists.return_value = False

        created_lease = MagicMock(spec=Lease)
        created_lease.tenant.id = 'tenant-uuid'

        with patch.object(LeaseService, '_get_unit_for_landlord', return_value=mock_unit), \
             patch.object(LeaseService, '_get_tenant_for_landlord', return_value=mock_tenant), \
             patch('apps.tenants.services.Lease.objects.create', return_value=created_lease) as mock_create:

            LeaseService.create_lease(landlord, {
                'unit_id': 'unit-uuid',
                'tenant_id': 'tenant-uuid',
                'rent_amount': Decimal('1500.00'),
                'start_date': '2026-04-27',
                'end_date': '2027-04-26',
                'payment_day': 5,
                'deposit_amount': Decimal('500.00'),
            })

        self.assertEqual(
            mock_create.call_args.kwargs['start_date'],
            datetime.date(2026, 4, 27),
        )
        self.assertEqual(
            mock_create.call_args.kwargs['end_date'],
            datetime.date(2027, 4, 26),
        )
        created_lease.generate_rent_schedules.assert_called_once_with(months=12)

    def test_create_lease_rejects_future_start_date(self):
        from apps.tenants.services import LeaseService
        from core.exceptions import InvalidLeaseDateException
        from apps.properties.models import Unit

        landlord = self._make_landlord()
        mock_unit = MagicMock(spec=Unit)
        mock_unit.is_vacant.return_value = True

        mock_tenant = MagicMock()
        mock_tenant.is_active = True
        mock_tenant.full_name = 'Alice Banda'
        mock_tenant.leases.filter.return_value.exists.return_value = False

        with patch.object(LeaseService, '_get_unit_for_landlord', return_value=mock_unit), \
             patch.object(LeaseService, '_get_tenant_for_landlord', return_value=mock_tenant), \
             patch('apps.tenants.services.timezone.localdate', return_value=datetime.date(2026, 4, 27)):

            with self.assertRaises(InvalidLeaseDateException):
                LeaseService.create_lease(landlord, {
                    'unit_id': 'unit-uuid',
                    'tenant_id': 'tenant-uuid',
                    'rent_amount': Decimal('1500.00'),
                    'start_date': '2026-06-01',
                    'payment_day': 1,
                })

    def test_generate_rent_schedules_does_not_backdate_before_lease_start(self):
        from apps.tenants.models import Lease

        lease = Lease(
            rent_amount=Decimal('1500.00'),
            start_date=datetime.date(2026, 4, 27),
            payment_day=1,
        )

        with patch('apps.payments.models.RentSchedule.objects.get_or_create') as mock_get_or_create:
            mock_get_or_create.return_value = (MagicMock(), True)
            lease.generate_rent_schedules(months=1)

        self.assertEqual(
            mock_get_or_create.call_args.kwargs['defaults']['due_date'],
            datetime.date(2026, 5, 1),
        )
