from django.contrib import admin
from .models import Tenant, Lease, TenantComplaint, TenantLoginCode


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone_number', 'normalized_phone_number', 'landlord', 'is_active', 'created_at']
    search_fields = ['full_name', 'phone_number', 'normalized_phone_number', 'national_id']
    list_filter = ['is_active']
    readonly_fields = ['normalized_phone_number', 'phone_verified_at', 'created_at', 'updated_at']


@admin.register(Lease)
class LeaseAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'unit', 'rent_amount', 'start_date', 'status']
    search_fields = ['tenant__full_name', 'unit__unit_number']
    list_filter = ['status']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TenantComplaint)
class TenantComplaintAdmin(admin.ModelAdmin):
    list_display = ['title', 'tenant', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['title', 'tenant__full_name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TenantLoginCode)
class TenantLoginCodeAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'delivery_channel', 'expires_at', 'used_at', 'created_at']
    list_filter = ['delivery_channel']
    search_fields = ['tenant__full_name', 'tenant__normalized_phone_number']
    readonly_fields = ['code_hash', 'created_at', 'updated_at']
