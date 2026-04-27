import graphene
from django.utils import timezone
from graphql import GraphQLError

from apps.notifications.models import Notification
from apps.payments.models import RentSchedule
from apps.payments.services import RentScheduleService
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease, Tenant

from .mutations import Mutation, get_landlord
from .types import (
    DashboardSummaryType,
    LandlordType,
    LeaseType,
    NotificationType,
    PaymentType,
    PropertyType,
    RentScheduleType,
    TenantType,
    UnitType,
)


class Query(graphene.ObjectType):
    me = graphene.Field(LandlordType)
    properties = graphene.List(PropertyType)
    property = graphene.Field(PropertyType, id=graphene.UUID(required=True))
    unit = graphene.Field(UnitType, id=graphene.UUID(required=True))
    tenants = graphene.List(TenantType, active=graphene.Boolean())
    tenant = graphene.Field(TenantType, id=graphene.UUID(required=True))
    tenant_payment_history = graphene.List(
        PaymentType,
        tenant_id=graphene.UUID(required=True),
    )
    leases = graphene.List(LeaseType, status=graphene.String())
    lease = graphene.Field(LeaseType, id=graphene.UUID(required=True))
    rent_schedules = graphene.List(
        RentScheduleType,
        month=graphene.Int(),
        year=graphene.Int(),
        status=graphene.String(),
    )
    rent_schedule = graphene.Field(RentScheduleType, id=graphene.UUID(required=True))
    dashboard = graphene.Field(DashboardSummaryType)
    notifications = graphene.List(
        NotificationType,
        status=graphene.String(),
        type=graphene.String(),
    )

    def resolve_me(self, info):
        return get_landlord(info)

    def resolve_properties(self, info):
        landlord = get_landlord(info)
        return Property.objects.filter(landlord=landlord).prefetch_related('units')

    def resolve_property(self, info, id):
        landlord = get_landlord(info)
        try:
            return Property.objects.prefetch_related('units').get(
                id=id,
                landlord=landlord,
            )
        except Property.DoesNotExist:
            raise GraphQLError('Property not found.')

    def resolve_unit(self, info, id):
        landlord = get_landlord(info)
        try:
            return Unit.objects.select_related('property').get(
                id=id,
                property__landlord=landlord,
            )
        except Unit.DoesNotExist:
            raise GraphQLError('Unit not found.')

    def resolve_tenants(self, info, active=None):
        landlord = get_landlord(info)
        queryset = Tenant.objects.filter(landlord=landlord)
        if active is not None:
            queryset = queryset.filter(is_active=active)
        return queryset

    def resolve_tenant(self, info, id):
        landlord = get_landlord(info)
        try:
            return Tenant.objects.get(id=id, landlord=landlord)
        except Tenant.DoesNotExist:
            raise GraphQLError('Tenant not found.')

    def resolve_tenant_payment_history(self, info, tenant_id):
        landlord = get_landlord(info)
        try:
            tenant = Tenant.objects.get(id=tenant_id, landlord=landlord)
        except Tenant.DoesNotExist:
            raise GraphQLError('Tenant not found.')
        return tenant.get_payment_history()

    def resolve_leases(self, info, status=None):
        landlord = get_landlord(info)
        queryset = Lease.objects.filter(
            unit__property__landlord=landlord
        ).select_related('tenant', 'unit__property')
        if status:
            queryset = queryset.filter(status=status.upper())
        return queryset

    def resolve_lease(self, info, id):
        landlord = get_landlord(info)
        try:
            return Lease.objects.select_related('tenant', 'unit__property').get(
                id=id,
                unit__property__landlord=landlord,
            )
        except Lease.DoesNotExist:
            raise GraphQLError('Lease not found.')

    def resolve_rent_schedules(self, info, month=None, year=None, status=None):
        landlord = get_landlord(info)
        now = timezone.now()
        queryset = RentScheduleService.get_schedules_for_month(
            landlord,
            month or now.month,
            year or now.year,
        )
        if status:
            queryset = queryset.filter(status=status.upper())
        return queryset

    def resolve_rent_schedule(self, info, id):
        landlord = get_landlord(info)
        try:
            return RentSchedule.objects.select_related(
                'lease__tenant',
                'lease__unit__property',
            ).prefetch_related('payments').get(
                id=id,
                lease__unit__property__landlord=landlord,
            )
        except RentSchedule.DoesNotExist:
            raise GraphQLError('Rent schedule not found.')

    def resolve_dashboard(self, info):
        landlord = get_landlord(info)
        summary = landlord.get_dashboard_summary()
        now = timezone.now()
        outstanding = RentScheduleService.get_schedules_for_month(
            landlord,
            now.month,
            now.year,
        ).filter(
            status__in=[RentSchedule.Status.PENDING, RentSchedule.Status.LATE]
        )
        return DashboardSummaryType(
            total_units=summary['total_units'],
            occupied_units=summary['occupied_units'],
            vacant_units=summary['vacant_units'],
            active_leases=summary['active_leases'],
            paid_this_month=summary['paid_this_month'],
            pending_this_month=summary['pending_this_month'],
            late_this_month=summary['late_this_month'],
            total_expected_this_month=summary['total_expected_this_month'],
            total_collected_this_month=summary['total_collected_this_month'],
            outstanding_schedules=list(outstanding),
        )

    def resolve_notifications(self, info, status=None, type=None):
        landlord = get_landlord(info)
        queryset = Notification.objects.filter(
            tenant__landlord=landlord
        ).select_related('tenant')
        if status:
            queryset = queryset.filter(status=status.upper())
        if type:
            queryset = queryset.filter(notification_type=type.upper())
        return queryset[:50]


schema = graphene.Schema(query=Query, mutation=Mutation)
