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
