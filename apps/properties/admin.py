from django.contrib import admin
from .models import Property, Unit


class UnitInline(admin.TabularInline):
    model = Unit
    extra = 0
    fields = ['unit_number', 'unit_type', 'status', 'base_rent_amount']
    readonly_fields = ['status']


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'country', 'landlord', 'created_at']
    search_fields = ['name', 'city', 'landlord__user__first_name']
    list_filter = ['country', 'city']
    inlines = [UnitInline]


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ['unit_number', 'property', 'unit_type', 'status', 'base_rent_amount']
    search_fields = ['unit_number', 'property__name']
    list_filter = ['status', 'unit_type']
