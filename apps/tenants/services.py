from django.db import transaction
from core.exceptions import (
    UnitAlreadyOccupiedException,
    LeaseAlreadyActiveException,
    TenantNotActiveException,
    UnauthorizedAccessException,
)
from .models import Tenant, Lease
from apps.properties.models import Unit


class TenantService:
    """Manages tenant lifecycle."""

    @staticmethod
    def create_tenant(landlord, data: dict) -> Tenant:
        return Tenant.objects.create(landlord=landlord, **data)

    @staticmethod
    def update_tenant(landlord, tenant_id: str, data: dict) -> Tenant:
        tenant = TenantService._get_tenant_or_raise(landlord, tenant_id)
        for field, value in data.items():
            setattr(tenant, field, value)
        tenant.save()
        return tenant

    @staticmethod
    def deactivate_tenant(landlord, tenant_id: str) -> Tenant:
        tenant = TenantService._get_tenant_or_raise(landlord, tenant_id)
        tenant.is_active = False
        tenant.save(update_fields=['is_active', 'updated_at'])
        return tenant

    @staticmethod
    def _get_tenant_or_raise(landlord, tenant_id: str) -> Tenant:
        try:
            return Tenant.objects.get(id=tenant_id, landlord=landlord)
        except Tenant.DoesNotExist:
            raise UnauthorizedAccessException(
                f"Tenant {tenant_id} not found or access denied."
            )


class LeaseService:
    """
    Orchestrates lease creation, activation, and termination.
    Coordinates Unit, Tenant, Lease, and RentSchedule atomically.
    """

    @staticmethod
    @transaction.atomic
    def create_lease(landlord, data: dict) -> Lease:
        """
        Creates a lease, marks unit as occupied, generates rent schedules.

        Expected data keys:
          unit_id, tenant_id, rent_amount, start_date,
          end_date (optional), payment_day, deposit_amount
        """
        unit = LeaseService._get_unit_for_landlord(landlord, str(data['unit_id']))
        tenant = LeaseService._get_tenant_for_landlord(landlord, str(data['tenant_id']))

        # Business rule: unit must be vacant
        if not unit.is_vacant():
            raise UnitAlreadyOccupiedException(
                f"Unit {unit.unit_number} is already occupied."
            )

        # Business rule: tenant must be active
        if not tenant.is_active:
            raise TenantNotActiveException(
                f"Tenant {tenant.full_name} is not active."
            )

        # Business rule: tenant cannot have two active leases simultaneously
        if tenant.leases.filter(status=Lease.Status.ACTIVE).exists():
            raise LeaseAlreadyActiveException(
                f"Tenant {tenant.full_name} already has an active lease."
            )

        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount=data['rent_amount'],
            start_date=data['start_date'],
            end_date=data.get('end_date'),
            payment_day=data.get('payment_day', 1),
            deposit_amount=data.get('deposit_amount', 0),
            status=Lease.Status.ACTIVE,
        )

        unit.mark_occupied()

        # Generate 12 months of rent schedules upfront
        lease.generate_rent_schedules(months=12)

        return lease

    @staticmethod
    @transaction.atomic
    def terminate_lease(landlord, lease_id: str) -> Lease:
        lease = LeaseService._get_lease_for_landlord(landlord, lease_id)
        lease.terminate()
        return lease

    @staticmethod
    def _get_unit_for_landlord(landlord, unit_id: str) -> Unit:
        try:
            return Unit.objects.get(id=unit_id, property__landlord=landlord)
        except Unit.DoesNotExist:
            raise UnauthorizedAccessException(f"Unit {unit_id} not found.")

    @staticmethod
    def _get_tenant_for_landlord(landlord, tenant_id: str) -> Tenant:
        try:
            return Tenant.objects.get(id=tenant_id, landlord=landlord)
        except Tenant.DoesNotExist:
            raise UnauthorizedAccessException(f"Tenant {tenant_id} not found.")

    @staticmethod
    def _get_lease_for_landlord(landlord, lease_id: str) -> Lease:
        try:
            return Lease.objects.get(
                id=lease_id,
                unit__property__landlord=landlord
            )
        except Lease.DoesNotExist:
            raise UnauthorizedAccessException(f"Lease {lease_id} not found.")
