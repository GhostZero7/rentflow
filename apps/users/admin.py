from django.contrib import admin
from .models import Landlord


@admin.register(Landlord)
class LandlordAdmin(admin.ModelAdmin):
    list_display = ['user', 'business_name', 'phone_number', 'country', 'currency']
    search_fields = ['user__first_name', 'user__last_name', 'business_name', 'phone_number']
    list_filter = ['country', 'currency']
