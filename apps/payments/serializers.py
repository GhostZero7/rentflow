from rest_framework import serializers
from .models import RentSchedule, Payment


class PaymentSerializer(serializers.ModelSerializer):
    payment_method_display = serializers.CharField(
        source='get_payment_method_display', read_only=True
    )

    class Meta:
        model = Payment
        fields = [
            'id', 'amount', 'payment_date', 'payment_method',
            'payment_method_display', 'transaction_reference',
            'notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class RecordPaymentSerializer(serializers.Serializer):
    rent_schedule_id = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=1)
    payment_date = serializers.DateField()
    payment_method = serializers.ChoiceField(choices=Payment.Method.choices)
    transaction_reference = serializers.CharField(required=False, allow_blank=True, default='')
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class RentScheduleSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='lease.tenant.full_name', read_only=True)
    tenant_phone = serializers.CharField(source='lease.tenant.phone_number', read_only=True)
    tenant_id = serializers.UUIDField(source='lease.tenant.id', read_only=True)
    unit_number = serializers.CharField(source='lease.unit.unit_number', read_only=True)
    property_name = serializers.CharField(source='lease.unit.property.name', read_only=True)
    outstanding_balance = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = RentSchedule
        fields = [
            'id', 'tenant_id', 'tenant_name', 'tenant_phone',
            'unit_number', 'property_name',
            'due_date', 'amount_due', 'amount_paid', 'outstanding_balance',
            'status', 'status_display', 'period_month', 'period_year',
            'payments', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_outstanding_balance(self, obj):
        return str(obj.outstanding_balance())
