from rest_framework import serializers
from .models import Property, Unit


class UnitSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    unit_type_display = serializers.CharField(source='get_unit_type_display', read_only=True)
    current_tenant = serializers.SerializerMethodField()

    class Meta:
        model = Unit
        fields = [
            'id', 'unit_number', 'unit_type', 'unit_type_display',
            'status', 'status_display', 'base_rent_amount',
            'current_tenant', 'created_at'
        ]
        read_only_fields = ['id', 'status', 'created_at']

    def get_current_tenant(self, obj):
        tenant = obj.get_current_tenant()
        if tenant:
            return {'id': str(tenant.id), 'name': tenant.full_name}
        return None


class UnitCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ['unit_number', 'unit_type', 'base_rent_amount']


class PropertySerializer(serializers.ModelSerializer):
    units = UnitSerializer(many=True, read_only=True)
    occupancy_rate = serializers.SerializerMethodField()
    total_units = serializers.SerializerMethodField()
    vacant_units = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
            'id', 'name', 'address', 'city', 'country',
            'total_units', 'vacant_units', 'occupancy_rate',
            'units', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_occupancy_rate(self, obj):
        return obj.get_occupancy_rate()

    def get_total_units(self, obj):
        return obj.units.count()

    def get_vacant_units(self, obj):
        return obj.units.filter(status=Unit.Status.VACANT).count()


class PropertyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = ['name', 'address', 'city', 'country']
