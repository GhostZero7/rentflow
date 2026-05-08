from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.utils import timezone
from apps.payments.models import Payment, RentSchedule, PaymentSubmission
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease
from apps.notifications.models import Notification


@login_required
def dashboard_view(request):
    """Main dashboard view"""
    landlord = request.user.landlord_profile
    now = timezone.now()
    
    # Get dashboard summary
    summary = landlord.get_dashboard_summary()
    summary['currency'] = landlord.currency
    
    # Calculate occupancy rate
    total_units = Unit.objects.filter(property__landlord=landlord).count()
    occupied_units = Unit.objects.filter(
        property__landlord=landlord,
        status=Unit.Status.OCCUPIED
    ).count()
    summary['occupancy_rate'] = round((occupied_units / total_units * 100) if total_units > 0 else 0, 1)
    
    # Calculate total outstanding
    outstanding_schedules = RentSchedule.objects.filter(
        lease__unit__property__landlord=landlord,
        status__in=[RentSchedule.Status.PENDING, RentSchedule.Status.LATE, RentSchedule.Status.PARTIALLY_PAID]
    )
    summary['total_outstanding'] = sum(s.outstanding_balance() for s in outstanding_schedules)
    summary['total_schedules'] = RentSchedule.objects.filter(
        lease__unit__property__landlord=landlord,
        period_month=now.month,
        period_year=now.year
    ).count()
    
    # Get recent payments (last 10)
    recent_payments = Payment.objects.filter(
        rent_schedule__lease__unit__property__landlord=landlord
    ).select_related(
        'rent_schedule__lease__tenant',
        'rent_schedule__lease__unit__property'
    ).order_by('-payment_date')[:10]
    
    # Get outstanding schedules
    outstanding = outstanding_schedules.select_related(
        'lease__tenant',
        'lease__unit__property'
    ).order_by('due_date')[:10]
    
    context = {
        'summary': summary,
        'recent_payments': recent_payments,
        'outstanding_schedules': outstanding,
        'current_month': now.strftime('%B'),
        'current_year': now.year,
    }
    
    return render(request, 'dashboard.html', context)


def login_view(request):
    """Login page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Welcome back!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'login.html')


@login_required
def logout_view(request):
    """Logout"""
    logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('login')
