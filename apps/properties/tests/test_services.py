"""
Tests for PropertyService.
"""
from django.test import TestCase
from unittest.mock import MagicMock, patch
from decimal import Decimal


class TestPropertyService(TestCase):

    def _make_landlord(self):
        landlord = MagicMock()
        landlord.id = 'landlord-uuid'
        return landlord

    def test_create_property_returns_property(self):
        from apps.properties.services import PropertyService
        from apps.properties.models import Property

        with patch.object(Property.objects, 'create') as mock_create:
            mock_prop = MagicMock(spec=Property)
            mock_create.return_value = mock_prop
            landlord = self._make_landlord()

            result = PropertyService.create_property(
                landlord, {'name': 'Sunset Flats', 'address': 'Lusaka', 'city': 'Lusaka', 'country': 'Zambia'}
            )
            mock_create.assert_called_once()
            self.assertEqual(result, mock_prop)
