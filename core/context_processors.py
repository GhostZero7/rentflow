from apps.notifications.models import Notification
from apps.payments.models import PaymentSubmission


def notifications_context(request):
    """Add notification counts to template context"""
    if not request.user.is_authenticated or not hasattr(request.user, 'landlord_profile'):
        return {}
    
    landlord = request.user.landlord_profile
    
    # Count unread notifications (pending or failed)
    unread_notifications = Notification.objects.filter(
        tenant__landlord=landlord,
        status__in=[Notification.Status.PENDING, Notification.Status.FAILED]
    ).count()
    
    # Count pending payment submissions
    pending_submissions = PaymentSubmission.objects.filter(
        tenant__landlord=landlord,
        status=PaymentSubmission.Status.PENDING
    ).count()
    
    # Total notification count (unread notifications + pending submissions)
    total_notification_count = unread_notifications + pending_submissions
    
    return {
        'unread_notifications_count': unread_notifications,
        'pending_submissions_count': pending_submissions,
        'total_notification_count': total_notification_count,
    }