from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsLandlord
from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def list(self, request):
        """
        List notifications for this landlord's tenants.
        Supports ?status=FAILED&type=REMINDER_LATE
        """
        notifications = Notification.objects.filter(
            tenant__landlord=self.get_landlord()
        ).select_related('tenant')

        status_filter = request.query_params.get('status')
        type_filter = request.query_params.get('type')

        if status_filter:
            notifications = notifications.filter(status=status_filter.upper())
        if type_filter:
            notifications = notifications.filter(
                notification_type=type_filter.upper()
            )

        serializer = NotificationSerializer(notifications[:50], many=True)
        return Response(serializer.data)
