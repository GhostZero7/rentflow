from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_date
from core.exceptions import (
    UnitAlreadyOccupiedException,
    LeaseAlreadyActiveException,
    TenantNotActiveException,
    UnauthorizedAccessException,
    TenantPhoneConflictException,
    InvalidLeaseDateException,
)
from .models import Tenant, Lease
from apps.properties.models import Unit
from .utils import normalize_phone_number


class TenantService:
    """Manages tenant lifecycle."""

    @staticmethod
    def create_tenant(landlord, data: dict) -> Tenant:
        TenantService._validate_phone_uniqueness(data['phone_number'])
        return Tenant.objects.create(landlord=landlord, **data)

    @staticmethod
    def update_tenant(landlord, tenant_id: str, data: dict) -> Tenant:
        tenant = TenantService._get_tenant_or_raise(landlord, tenant_id)
        if 'phone_number' in data and data['phone_number']:
            TenantService._validate_phone_uniqueness(
                data['phone_number'],
                exclude_id=tenant.id,
            )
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

    @staticmethod
    def _validate_phone_uniqueness(phone_number: str, exclude_id=None):
        normalized = normalize_phone_number(phone_number)
        queryset = Tenant.objects.filter(normalized_phone_number=normalized)
        if exclude_id is not None:
            queryset = queryset.exclude(id=exclude_id)
        if queryset.exists():
            raise TenantPhoneConflictException(
                f"The phone number {normalized} is already assigned to another tenant."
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

        start_date = LeaseService._coerce_date(
            data['start_date'],
            field_name='start date',
            required=True,
        )
        end_date = LeaseService._coerce_date(
            data.get('end_date'),
            field_name='end date',
            required=False,
        )
        LeaseService._validate_lease_dates(start_date, end_date)

        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount=data['rent_amount'],
            start_date=start_date,
            end_date=end_date,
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

    @staticmethod
    def _coerce_date(value, field_name: str, required: bool):
        if value in (None, ''):
            if required:
                raise ValueError(f'{field_name.capitalize()} is required.')
            return None
        if hasattr(value, 'year') and hasattr(value, 'month') and hasattr(value, 'day'):
            return value

        parsed = parse_date(str(value))
        if parsed is None:
            raise ValueError(f'Invalid {field_name}. Use YYYY-MM-DD.')
        return parsed

    @staticmethod
    def _validate_lease_dates(start_date, end_date):
        today = timezone.localdate()
        if start_date > today:
            raise InvalidLeaseDateException(
                f'Lease start date cannot be in the future. Today is {today.isoformat()}.'
            )
        if end_date is not None and end_date < start_date:
            raise InvalidLeaseDateException(
                'Lease end date cannot be earlier than the start date.'
            )
