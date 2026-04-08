from rest_framework import serializers
from .models import Tenant, Lease


class TenantSerializer(serializers.ModelSerializer):
    outstanding_balance = serializers.SerializerMethodField()
    active_lease_id = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = [
            'id', 'full_name', 'phone_number', 'national_id',
            'email', 'emergency_contact_name', 'emergency_contact_phone',
            'is_active', 'outstanding_balance', 'active_lease_id', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_outstanding_balance(self, obj):
        return str(obj.get_outstanding_balance())

    def get_active_lease_id(self, obj):
        lease = obj.get_active_lease()
        return str(lease.id) if lease else None


class TenantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = [
            'full_name', 'phone_number', 'national_id',
            'email', 'emergency_contact_name', 'emergency_contact_phone'
        ]


class LeaseCreateSerializer(serializers.Serializer):
    unit_id = serializers.UUIDField()
    tenant_id = serializers.UUIDField()
    rent_amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=1)
    start_date = serializers.DateField()
    end_date = serializers.DateField(required=False, allow_null=True)
    payment_day = serializers.IntegerField(min_value=1, max_value=28, default=1)
    deposit_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )


class LeaseSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='tenant.full_name', read_only=True)
    tenant_phone = serializers.CharField(source='tenant.phone_number', read_only=True)
    unit_number = serializers.CharField(source='unit.unit_number', read_only=True)
    property_name = serializers.CharField(source='unit.property.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Lease
        fields = [
            'id', 'tenant_name', 'tenant_phone', 'unit_number', 'property_name',
            'rent_amount', 'start_date', 'end_date', 'status', 'status_display',
            'payment_day', 'deposit_amount', 'created_at'
        ]
        read_only_fields = ['id', 'status', 'created_at']
