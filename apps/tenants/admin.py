from django.contrib import admin
from .models import Tenant, Lease


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone_number', 'landlord', 'is_active', 'created_at']
    search_fields = ['full_name', 'phone_number', 'national_id']
    list_filter = ['is_active']


@admin.register(Lease)
class LeaseAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'unit', 'rent_amount', 'start_date', 'status']
    search_fields = ['tenant__full_name', 'unit__unit_number']
    list_filter = ['status']
    readonly_fields = ['created_at', 'updated_at']
