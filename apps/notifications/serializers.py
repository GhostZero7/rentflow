from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='tenant.full_name', read_only=True)
    notification_type_display = serializers.CharField(
        source='get_notification_type_display', read_only=True
    )
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'tenant_name', 'notification_type', 'notification_type_display',
            'channel', 'message', 'status', 'status_display',
            'failure_reason', 'sent_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'sent_at']
