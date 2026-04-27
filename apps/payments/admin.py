from django.contrib import admin
from .models import RentSchedule, Payment, PaymentSubmission


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['id', 'amount', 'payment_date', 'payment_method',
                       'transaction_reference', 'recorded_by', 'created_at']
    can_delete = False


@admin.register(RentSchedule)
class RentScheduleAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'due_date', 'amount_due', 'amount_paid', 'status']
    list_filter = ['status', 'period_year', 'period_month']
    search_fields = ['lease__tenant__full_name', 'lease__unit__unit_number']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'payment_method', 'transaction_reference',
                    'recorded_by', 'created_at']
    list_filter = ['payment_method']
    search_fields = ['transaction_reference', 'rent_schedule__lease__tenant__full_name']
    readonly_fields = ['id', 'created_at']

    def has_delete_permission(self, request, obj=None):
        # Payments are immutable audit records
        return False


@admin.register(PaymentSubmission)
class PaymentSubmissionAdmin(admin.ModelAdmin):
    list_display = [
        '__str__',
        'parsed_provider',
        'parsed_amount',
        'status',
        'created_at',
    ]
    list_filter = ['status', 'parsed_provider', 'payment_method']
    search_fields = [
        'tenant__full_name',
        'transaction_reference',
        'parsed_sender_phone',
    ]
    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'confirmed_at',
        'rejected_at',
    ]
