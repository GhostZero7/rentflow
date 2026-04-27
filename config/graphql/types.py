import graphene
from django.contrib.auth import get_user_model
from graphene_django import DjangoObjectType

from apps.notifications.models import Notification
from apps.payments.models import Payment, RentSchedule
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease, Tenant
from apps.users.models import Landlord

User = get_user_model()


class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')


class LandlordType(DjangoObjectType):
    full_name = graphene.String()

    class Meta:
        model = Landlord
        fields = (
            'id',
            'user',
            'business_name',
            'phone_number',
            'country',
            'currency',
            'created_at',
        )

    def resolve_full_name(self, info):
        return self.user.get_full_name()


class CurrentTenantType(graphene.ObjectType):
    id = graphene.UUID(required=True)
    name = graphene.String(required=True)


class UnitType(DjangoObjectType):
    status_display = graphene.String()
    unit_type_display = graphene.String()
    current_tenant = graphene.Field(CurrentTenantType)

    class Meta:
        model = Unit
        fields = (
            'id',
            'property',
            'unit_number',
            'unit_type',
            'status',
            'base_rent_amount',
            'created_at',
        )

    def resolve_status_display(self, info):
        return self.get_status_display()

    def resolve_unit_type_display(self, info):
        return self.get_unit_type_display()

    def resolve_current_tenant(self, info):
        tenant = self.get_current_tenant()
        if tenant is None:
            return None
        return CurrentTenantType(id=tenant.id, name=tenant.full_name)


class PropertyType(DjangoObjectType):
    occupancy_rate = graphene.Float()
    total_units = graphene.Int()
    vacant_units = graphene.Int()

    class Meta:
        model = Property
        fields = (
            'id',
            'landlord',
            'name',
            'address',
            'city',
            'country',
            'units',
            'created_at',
        )

    def resolve_occupancy_rate(self, info):
        return self.get_occupancy_rate()

    def resolve_total_units(self, info):
        return self.units.count()

    def resolve_vacant_units(self, info):
        return self.units.filter(status=Unit.Status.VACANT).count()


class TenantType(DjangoObjectType):
    outstanding_balance = graphene.Decimal()
    active_lease_id = graphene.UUID()

    class Meta:
        model = Tenant
        fields = (
            'id',
            'landlord',
            'full_name',
            'phone_number',
            'national_id',
            'email',
            'emergency_contact_name',
            'emergency_contact_phone',
            'is_active',
            'created_at',
        )

    def resolve_outstanding_balance(self, info):
        return self.get_outstanding_balance()

    def resolve_active_lease_id(self, info):
        lease = self.get_active_lease()
        return lease.id if lease else None


class LeaseType(DjangoObjectType):
    tenant_name = graphene.String()
    tenant_phone = graphene.String()
    unit_number = graphene.String()
    property_name = graphene.String()
    status_display = graphene.String()

    class Meta:
        model = Lease
        fields = (
            'id',
            'tenant',
            'unit',
            'rent_amount',
            'start_date',
            'end_date',
            'status',
            'payment_day',
            'deposit_amount',
            'created_at',
        )

    def resolve_tenant_name(self, info):
        return self.tenant.full_name

    def resolve_tenant_phone(self, info):
        return self.tenant.phone_number

    def resolve_unit_number(self, info):
        return self.unit.unit_number

    def resolve_property_name(self, info):
        return self.unit.property.name

    def resolve_status_display(self, info):
        return self.get_status_display()


class PaymentType(DjangoObjectType):
    payment_method = graphene.String()
    payment_method_display = graphene.String()

    class Meta:
        model = Payment
        fields = (
            'id',
            'rent_schedule',
            'amount',
            'payment_date',
            'payment_method',
            'transaction_reference',
            'notes',
            'created_at',
        )

    def resolve_payment_method_display(self, info):
        return self.get_payment_method_display()

    def resolve_payment_method(self, info):
        return self.payment_method


class RentScheduleType(DjangoObjectType):
    tenant_name = graphene.String()
    tenant_phone = graphene.String()
    tenant_id = graphene.UUID()
    unit_number = graphene.String()
    property_name = graphene.String()
    outstanding_balance = graphene.Decimal()
    status_display = graphene.String()

    class Meta:
        model = RentSchedule
        fields = (
            'id',
            'lease',
            'due_date',
            'amount_due',
            'amount_paid',
            'status',
            'period_month',
            'period_year',
            'payments',
            'created_at',
        )

    def resolve_tenant_name(self, info):
        return self.lease.tenant.full_name

    def resolve_tenant_phone(self, info):
        return self.lease.tenant.phone_number

    def resolve_tenant_id(self, info):
        return self.lease.tenant.id

    def resolve_unit_number(self, info):
        return self.lease.unit.unit_number

    def resolve_property_name(self, info):
        return self.lease.unit.property.name

    def resolve_outstanding_balance(self, info):
        return self.outstanding_balance()

    def resolve_status_display(self, info):
        return self.get_status_display()


class NotificationType(DjangoObjectType):
    tenant_name = graphene.String()
    notification_type_display = graphene.String()
    status_display = graphene.String()

    class Meta:
        model = Notification
        fields = (
            'id',
            'tenant',
            'rent_schedule',
            'notification_type',
            'channel',
            'message',
            'status',
            'failure_reason',
            'sent_at',
            'created_at',
        )

    def resolve_tenant_name(self, info):
        return self.tenant.full_name

    def resolve_notification_type_display(self, info):
        return self.get_notification_type_display()

    def resolve_status_display(self, info):
        return self.get_status_display()


class DashboardSummaryType(graphene.ObjectType):
    total_units = graphene.Int(required=True)
    occupied_units = graphene.Int(required=True)
    vacant_units = graphene.Int(required=True)
    active_leases = graphene.Int(required=True)
    paid_this_month = graphene.Int(required=True)
    pending_this_month = graphene.Int(required=True)
    late_this_month = graphene.Int(required=True)
    total_expected_this_month = graphene.Decimal(required=True)
    total_collected_this_month = graphene.Decimal(required=True)
    outstanding_schedules = graphene.List(RentScheduleType, required=True)


class ReceiptType(graphene.ObjectType):
    payment_id = graphene.ID(required=True)
    tenant_name = graphene.String(required=True)
    unit = graphene.String(required=True)
    property = graphene.String(required=True)
    amount = graphene.String(required=True)
    payment_method = graphene.String(required=True)
    transaction_reference = graphene.String()
    payment_date = graphene.String(required=True)
    period = graphene.String(required=True)


class MobileMoneyParseResultType(graphene.ObjectType):
    provider = graphene.String(required=True)
    amount = graphene.Decimal(required=True)
    sender_phone = graphene.String(required=True)
    transaction_reference = graphene.String(required=True)
    payment_method = graphene.String(required=True)


class MobileMoneyRecordPayload(graphene.ObjectType):
    message = graphene.String(required=True)
    parsed = graphene.Field(MobileMoneyParseResultType, required=True)
    tenant = graphene.Field(TenantType, required=True)
    rent_schedule = graphene.Field(RentScheduleType, required=True)
    payment = graphene.Field(PaymentType, required=True)
    receipt = graphene.Field(ReceiptType, required=True)
