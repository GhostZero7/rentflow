from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'notification_type', 'channel', 'status', 'sent_at', 'created_at']
    list_filter = ['notification_type', 'channel', 'status']
    search_fields = ['tenant__full_name', 'tenant__phone_number']
    readonly_fields = ['id', 'created_at', 'sent_at', 'message']
