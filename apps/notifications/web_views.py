from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification


@login_required
def notifications_list(request):
    """List all notifications"""
    landlord = request.user.landlord_profile
    
    # Get filter parameter
    status_filter = request.GET.get('status', '')
    
    # Base query
    notifications = Notification.objects.filter(
        tenant__landlord=landlord
    ).select_related('tenant', 'rent_schedule').order_by('-created_at')
    
    # Apply filter
    if status_filter:
        notifications = notifications.filter(status=status_filter)
    
    # Stats
    total = notifications.count()
    sent = notifications.filter(status=Notification.Status.SENT).count()
    failed = notifications.filter(status=Notification.Status.FAILED).count()
    pending = notifications.filter(status=Notification.Status.PENDING).count()
    
    context = {
        'notifications': notifications[:100],  # Limit to 100
        'status_filter': status_filter,
        'stats': {
            'total': total,
            'sent': sent,
            'failed': failed,
            'pending': pending,
        }
    }
    return render(request, 'notifications/list.html', context)
