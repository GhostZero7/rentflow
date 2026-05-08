from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Notification
from .services import NotificationService
from .tasks import mark_overdue_and_notify_task, send_due_reminders_task
from apps.payments.models import PaymentSubmission


@login_required
def notifications_list(request):
    """List all notifications and payment submissions needing attention"""
    landlord = request.user.landlord_profile

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'send_due_now':
            result = send_due_reminders_task.run()
            messages.success(
                request,
                f"Due reminders processed: sent {result['sent']}, failed {result['failed']}.",
            )
            return redirect('notifications_list')
        if action == 'send_late_now':
            result = mark_overdue_and_notify_task.run()
            messages.success(
                request,
                (
                    f"Late reminders processed: marked {result['marked_late']} late, "
                    f"sent {result['reminders_sent']}, failed {result['reminders_failed']}."
                ),
            )
            return redirect('notifications_list')
    
    # Get filter parameter
    status_filter = request.GET.get('status', '')
    
    # Base query for notifications
    notifications = Notification.objects.filter(
        tenant__landlord=landlord
    ).select_related('tenant', 'rent_schedule').order_by('-created_at')
    
    # Apply filter
    if status_filter:
        notifications = notifications.filter(status=status_filter)
    
    # Get payment submissions that need attention
    payment_submissions = PaymentSubmission.objects.filter(
        tenant__landlord=landlord,
        status=PaymentSubmission.Status.PENDING
    ).select_related(
        'tenant',
        'suggested_rent_schedule',
        'suggested_rent_schedule__lease__unit__property'
    ).order_by('-created_at')
    
    # Stats for notifications
    total_notifications = notifications.count()
    sent = notifications.filter(status=Notification.Status.SENT).count()
    failed = notifications.filter(status=Notification.Status.FAILED).count()
    pending = notifications.filter(status=Notification.Status.PENDING).count()
    
    # Stats for payment submissions
    total_submissions = payment_submissions.count()
    
    context = {
        'notifications': notifications[:50],  # Limit to 50
        'payment_submissions': payment_submissions[:20],  # Limit to 20
        'status_filter': status_filter,
        'stats': {
            'total_notifications': total_notifications,
            'sent': sent,
            'failed': failed,
            'pending': pending,
            'total_submissions': total_submissions,
            'total_items': total_notifications + total_submissions,
        }
    }
    return render(request, 'notifications/list.html', context)


@login_required
def resend_notification(request, notification_id):
    landlord = request.user.landlord_profile
    if request.method != 'POST':
        return redirect('notifications_list')

    notification = get_object_or_404(
        Notification.objects.select_related('tenant', 'rent_schedule'),
        id=notification_id,
        tenant__landlord=landlord,
    )

    try:
        NotificationService().resend_notification(notification)
        messages.success(request, f'Notification resent to {notification.tenant.full_name}.')
    except Exception as exc:
        messages.error(request, f'Could not resend notification: {exc}')
    return redirect('notifications_list')
