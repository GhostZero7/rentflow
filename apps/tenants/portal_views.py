from functools import wraps

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.payments.mobile_money import MobileMoneyParser

from core.exceptions import TenantLoginException

from .auth import TenantAuthService
from .models import Tenant, TenantComplaint


def tenant_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        tenant_id = request.session.get(TenantAuthService.SESSION_KEY)
        if tenant_id is None:
            messages.error(request, 'Please log in to access the tenant portal.')
            return redirect('tenant_portal_login')

        tenant = Tenant.objects.filter(id=tenant_id, is_active=True).first()
        if tenant is None:
            request.session.pop(TenantAuthService.SESSION_KEY, None)
            messages.error(request, 'Your tenant session has expired.')
            return redirect('tenant_portal_login')

        request.tenant_portal_user = tenant
        return view_func(request, *args, **kwargs)

    return wrapper


def tenant_login_view(request):
    if request.session.get(TenantAuthService.SESSION_KEY):
        return redirect('tenant_portal_dashboard')

    if request.method == 'POST':
        phone_number = request.POST.get('phone_number', '')
        try:
            auth_service = TenantAuthService()
            tenant = auth_service.request_login_code(phone_number)
            request.session[TenantAuthService.PENDING_PHONE_KEY] = tenant.normalized_phone_number
            messages.success(
                request,
                'A one-time login code has been sent to the tenant WhatsApp number on file.',
            )
            return redirect('tenant_portal_verify')
        except TenantLoginException as exc:
            messages.error(request, str(exc))

    return render(request, 'tenant_portal/login.html')


def tenant_verify_view(request):
    pending_phone = request.session.get(TenantAuthService.PENDING_PHONE_KEY)
    if not pending_phone:
        messages.info(request, 'Start by entering your WhatsApp number.')
        return redirect('tenant_portal_login')

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        try:
            auth_service = TenantAuthService()
            tenant = auth_service.verify_login_code(pending_phone, code)
            request.session[TenantAuthService.SESSION_KEY] = str(tenant.id)
            request.session.pop(TenantAuthService.PENDING_PHONE_KEY, None)
            messages.success(request, f'Welcome back, {tenant.full_name}.')
            return redirect('tenant_portal_dashboard')
        except TenantLoginException as exc:
            messages.error(request, str(exc))

    context = {
        'pending_phone': pending_phone,
    }
    return render(request, 'tenant_portal/verify.html', context)


def tenant_magic_link_view(request, token):
    try:
        auth_service = TenantAuthService()
        tenant = auth_service.authenticate_magic_link(token)
        request.session[TenantAuthService.SESSION_KEY] = str(tenant.id)
        request.session.pop(TenantAuthService.PENDING_PHONE_KEY, None)
        messages.success(request, f'Welcome, {tenant.full_name}.')
        if request.GET.get('next') == 'payment':
            return redirect('tenant_payment_submission_create')
        return redirect('tenant_portal_dashboard')
    except TenantLoginException as exc:
        messages.error(request, str(exc))
        return redirect('tenant_portal_login')


def tenant_logout_view(request):
    request.session.pop(TenantAuthService.SESSION_KEY, None)
    request.session.pop(TenantAuthService.PENDING_PHONE_KEY, None)
    messages.success(request, 'You have been logged out of the tenant portal.')
    return redirect('tenant_portal_login')


@tenant_required
def tenant_dashboard_view(request):
    tenant = request.tenant_portal_user
    active_lease = tenant.get_active_lease()
    schedules = tenant.get_open_schedules()[:10]
    payments = tenant.get_payment_history()[:10]
    complaints = tenant.complaints.all()[:10]
    context = {
        'tenant': tenant,
        'active_lease': active_lease,
        'open_schedules': schedules,
        'payment_history': payments,
        'complaints': complaints,
        'payment_submissions': tenant.payment_submissions.all()[:10],
        'outstanding_balance': tenant.get_outstanding_balance(),
        'currency': tenant.landlord.currency,
    }
    return render(request, 'tenant_portal/dashboard.html', context)


@tenant_required
def tenant_payment_submission_create_view(request):
    tenant = request.tenant_portal_user
    active_lease = tenant.get_active_lease()

    if request.method == 'POST':
        sms_text = request.POST.get('sms_text', '').strip()
        screenshot = request.FILES.get('screenshot')

        try:
            parser = MobileMoneyParser()
            result = parser.create_payment_submission(
                tenant=tenant,
                sms_text=sms_text,
                screenshot=screenshot,
            )
            messages.success(
                request,
                (
                    'Your payment confirmation was submitted. '
                    'It is now waiting for landlord approval before it appears as paid.'
                ),
            )
            return redirect(
                'tenant_payment_submission_detail',
                submission_id=result['submission'].id,
            )
        except Exception as exc:
            messages.error(request, str(exc))

    return render(
        request,
        'tenant_portal/payment_submission_create.html',
        {'tenant': tenant, 'active_lease': active_lease},
    )


@tenant_required
def tenant_payment_submission_detail_view(request, submission_id):
    tenant = request.tenant_portal_user
    submission = get_object_or_404(
        tenant.payment_submissions.select_related('suggested_rent_schedule'),
        id=submission_id,
    )
    return render(
        request,
        'tenant_portal/payment_submission_detail.html',
        {'tenant': tenant, 'submission': submission, 'currency': tenant.landlord.currency},
    )


@tenant_required
def tenant_complaint_create_view(request):
    tenant = request.tenant_portal_user
    active_lease = tenant.get_active_lease()

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        image = request.FILES.get('image')

        if not title or not description:
            messages.error(request, 'Please provide both a title and description.')
        else:
            complaint = TenantComplaint.objects.create(
                tenant=tenant,
                lease=active_lease,
                title=title,
                description=description,
                image=image,
            )
            messages.success(request, f'Complaint "{complaint.title}" submitted successfully.')
            return redirect('tenant_portal_dashboard')

    return render(
        request,
        'tenant_portal/complaint_create.html',
        {'tenant': tenant, 'active_lease': active_lease},
    )


@tenant_required
def tenant_complaint_detail_view(request, complaint_id):
    tenant = request.tenant_portal_user
    complaint = get_object_or_404(TenantComplaint, id=complaint_id, tenant=tenant)
    return render(
        request,
        'tenant_portal/complaint_detail.html',
        {'tenant': tenant, 'complaint': complaint, 'currency': tenant.landlord.currency},
    )
