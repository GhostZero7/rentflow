from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import Tenant, Lease
from .auth import TenantAuthService
from .services import TenantService, LeaseService
from apps.properties.models import Unit


@login_required
def tenants_list(request):
    """List all tenants"""
    landlord = request.user.landlord_profile
    tenants = Tenant.objects.filter(landlord=landlord).prefetch_related('leases')
    
    # Add active lease info
    for tenant in tenants:
        tenant.active_lease = tenant.get_active_lease()
        tenant.outstanding = tenant.get_outstanding_balance()
    
    context = {
        'tenants': tenants,
    }
    return render(request, 'tenants/list.html', context)


@login_required
def tenant_detail(request, tenant_id):
    """Tenant detail with payment history"""
    landlord = request.user.landlord_profile
    tenant = get_object_or_404(Tenant, id=tenant_id, landlord=landlord)
    
    active_lease = tenant.get_active_lease()
    payment_history = tenant.get_payment_history()[:20]
    outstanding = tenant.get_outstanding_balance()
    magic_link_token = TenantAuthService().generate_magic_link_token(tenant)
    tenant_portal_link = request.build_absolute_uri(
        reverse('tenant_magic_link', args=[magic_link_token]) + '?next=payment'
    )
    
    context = {
        'tenant': tenant,
        'active_lease': active_lease,
        'payment_history': payment_history,
        'outstanding': outstanding,
        'currency': landlord.currency,
        'tenant_portal_link': tenant_portal_link,
    }
    return render(request, 'tenants/detail.html', context)


@login_required
def tenant_create(request):
    """Create new tenant"""
    if request.method == 'POST':
        landlord = request.user.landlord_profile
        data = {
            'full_name': request.POST.get('full_name'),
            'phone_number': request.POST.get('phone_number'),
            'national_id': request.POST.get('national_id', ''),
            'email': request.POST.get('email', ''),
            'emergency_contact_name': request.POST.get('emergency_contact_name', ''),
            'emergency_contact_phone': request.POST.get('emergency_contact_phone', ''),
        }
        
        try:
            tenant = TenantService.create_tenant(landlord, data)
            messages.success(request, f'Tenant "{tenant.full_name}" created successfully!')
            return redirect('tenant_detail', tenant_id=tenant.id)
        except Exception as e:
            messages.error(request, f'Error creating tenant: {str(e)}')
    
    return render(request, 'tenants/create.html')


@login_required
def lease_create(request):
    """Create new lease"""
    landlord = request.user.landlord_profile
    
    if request.method == 'POST':
        data = {
            'unit_id': request.POST.get('unit_id'),
            'tenant_id': request.POST.get('tenant_id'),
            'rent_amount': request.POST.get('rent_amount'),
            'start_date': request.POST.get('start_date'),
            'end_date': request.POST.get('end_date') or None,
            'payment_day': int(request.POST.get('payment_day', 1)),
            'deposit_amount': request.POST.get('deposit_amount', 0),
        }
        
        try:
            lease = LeaseService.create_lease(landlord, data)
            messages.success(request, 'Lease created successfully! Rent schedules generated.')
            return redirect('tenant_detail', tenant_id=lease.tenant.id)
        except Exception as e:
            messages.error(request, f'Error creating lease: {str(e)}')
    
    # Get available units and active tenants
    vacant_units = Unit.objects.filter(
        property__landlord=landlord,
        status=Unit.Status.VACANT
    ).select_related('property')
    
    active_tenants = Tenant.objects.filter(
        landlord=landlord,
        is_active=True
    ).exclude(
        leases__status=Lease.Status.ACTIVE
    )
    
    context = {
        'vacant_units': vacant_units,
        'active_tenants': active_tenants,
    }
    return render(request, 'tenants/lease_create.html', context)


@login_required
def lease_terminate(request, lease_id):
    """Terminate a lease"""
    landlord = request.user.landlord_profile
    
    if request.method == 'POST':
        try:
            lease = LeaseService.terminate_lease(landlord, str(lease_id))
            messages.success(request, f'Lease terminated. Unit {lease.unit.unit_number} is now vacant.')
            return redirect('tenant_detail', tenant_id=lease.tenant.id)
        except Exception as e:
            messages.error(request, f'Error terminating lease: {str(e)}')
    
    return redirect('tenants_list')
