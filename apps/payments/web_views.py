from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import RentSchedule, Payment
from .services import PaymentService


@login_required
def payments_list(request):
    """List all rent schedules with filters"""
    landlord = request.user.landlord_profile
    
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    month = request.GET.get('month', timezone.now().month)
    year = request.GET.get('year', timezone.now().year)
    
    # Base query
    schedules = RentSchedule.objects.filter(
        lease__unit__property__landlord=landlord
    ).select_related(
        'lease__tenant',
        'lease__unit__property'
    ).order_by('-period_year', '-period_month', 'due_date')
    
    # Apply filters
    if status_filter:
        schedules = schedules.filter(status=status_filter)
    
    if month and year:
        schedules = schedules.filter(period_month=month, period_year=year)
    
    context = {
        'schedules': schedules[:50],  # Limit to 50
        'status_filter': status_filter,
        'current_month': month,
        'current_year': year,
        'currency': landlord.currency,
    }
    return render(request, 'payments/list.html', context)


@login_required
def record_payment(request, schedule_id):
    """Record a payment for a rent schedule"""
    landlord = request.user.landlord_profile
    schedule = get_object_or_404(
        RentSchedule,
        id=schedule_id,
        lease__unit__property__landlord=landlord
    )
    
    if request.method == 'POST':
        data = {
            'rent_schedule_id': str(schedule_id),
            'amount': request.POST.get('amount'),
            'payment_date': request.POST.get('payment_date', timezone.now().date()),
            'payment_method': request.POST.get('payment_method'),
            'transaction_reference': request.POST.get('transaction_reference', ''),
            'notes': request.POST.get('notes', ''),
        }
        
        try:
            payment_service = PaymentService()
            payment = payment_service.record_payment(landlord, data)
            messages.success(request, f'Payment of {landlord.currency} {payment.amount} recorded successfully!')
            return redirect('payments_list')
        except Exception as e:
            messages.error(request, f'Error recording payment: {str(e)}')
    
    context = {
        'schedule': schedule,
        'tenant': schedule.lease.tenant,
        'unit': schedule.lease.unit,
        'property': schedule.lease.unit.property,
        'currency': landlord.currency,
        'payment_methods': Payment.Method.choices,
    }
    return render(request, 'payments/record.html', context)


@login_required
def payment_detail(request, payment_id):
    """View payment receipt"""
    landlord = request.user.landlord_profile
    payment = get_object_or_404(
        Payment,
        id=payment_id,
        rent_schedule__lease__unit__property__landlord=landlord
    )
    
    receipt = payment.get_receipt_data()
    
    context = {
        'payment': payment,
        'receipt': receipt,
        'currency': landlord.currency,
    }
    return render(request, 'payments/receipt.html', context)
