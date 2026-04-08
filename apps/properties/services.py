from core.exceptions import UnauthorizedAccessException
from .models import Property, Unit


class PropertyService:
    """Handles property and unit lifecycle for a landlord."""

    @staticmethod
    def create_property(landlord, data: dict) -> Property:
        return Property.objects.create(landlord=landlord, **data)

    @staticmethod
    def update_property(landlord, property_id: str, data: dict) -> Property:
        prop = PropertyService._get_property_or_raise(landlord, property_id)
        for field, value in data.items():
            setattr(prop, field, value)
        prop.save()
        return prop

    @staticmethod
    def delete_property(landlord, property_id: str):
        prop = PropertyService._get_property_or_raise(landlord, property_id)
        prop.delete()

    @staticmethod
    def create_unit(landlord, property_id: str, data: dict) -> Unit:
        prop = PropertyService._get_property_or_raise(landlord, property_id)
        return Unit.objects.create(property=prop, **data)

    @staticmethod
    def update_unit(landlord, unit_id: str, data: dict) -> Unit:
        unit = PropertyService._get_unit_or_raise(landlord, unit_id)
        for field, value in data.items():
            setattr(unit, field, value)
        unit.save()
        return unit

    @staticmethod
    def delete_unit(landlord, unit_id: str):
        unit = PropertyService._get_unit_or_raise(landlord, unit_id)
        unit.delete()

    @staticmethod
    def _get_property_or_raise(landlord, property_id: str) -> Property:
        try:
            return Property.objects.get(id=property_id, landlord=landlord)
        except Property.DoesNotExist:
            raise UnauthorizedAccessException(
                f"Property {property_id} not found or access denied."
            )

    @staticmethod
    def _get_unit_or_raise(landlord, unit_id: str) -> Unit:
        try:
            return Unit.objects.get(id=unit_id, property__landlord=landlord)
        except Unit.DoesNotExist:
            raise UnauthorizedAccessException(
                f"Unit {unit_id} not found or access denied."
            )
