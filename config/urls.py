from django.contrib import admin
from core.views import LandingPageView
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from config.graphql.views import AuthenticatedGraphQLView

# Web views
from apps.users.web_views import dashboard_view, login_view, logout_view
from apps.properties.web_views import (
    properties_list, property_detail, property_create, unit_create
)
from apps.tenants.web_views import (
    tenants_list, tenant_detail, tenant_create, lease_create, lease_terminate
)
from apps.tenants.portal_views import (
    tenant_login_view, tenant_verify_view, tenant_logout_view,
    tenant_dashboard_view, tenant_complaint_create_view, tenant_complaint_detail_view,
    tenant_magic_link_view, tenant_payment_submission_create_view,
    tenant_payment_submission_detail_view
)
from apps.payments.web_views import (
    payments_list, record_payment, payment_detail, payment_submission_detail,
    confirm_payment_submission, reject_payment_submission
)
from apps.notifications.web_views import notifications_list
from apps.notifications.web_views import resend_notification

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', LandingPageView.as_view(), name='landing'),
    
    # Web App - Auth
    path('app/login/', login_view, name='login'),
    path('app/logout/', logout_view, name='logout'),
    
    # Web App - Dashboard
    path('app/', dashboard_view, name='dashboard'),
    
    # Web App - Properties
    path('app/properties/', properties_list, name='properties_list'),
    path('app/properties/create/', property_create, name='property_create'),
    path('app/properties/<uuid:property_id>/', property_detail, name='property_detail'),
    path('app/properties/<uuid:property_id>/units/create/', unit_create, name='unit_create'),
    
    # Web App - Tenants
    path('app/tenants/', tenants_list, name='tenants_list'),
    path('app/tenants/create/', tenant_create, name='tenant_create'),
    path('app/tenants/<uuid:tenant_id>/', tenant_detail, name='tenant_detail'),
    path('app/leases/create/', lease_create, name='lease_create'),
    path('app/leases/<uuid:lease_id>/terminate/', lease_terminate, name='lease_terminate'),
    
    # Web App - Payments
    path('app/payments/', payments_list, name='payments_list'),
    path('app/payments/record/<uuid:schedule_id>/', record_payment, name='record_payment'),
    path('app/payments/<uuid:payment_id>/', payment_detail, name='payment_detail'),
    path(
        'app/payments/submissions/<uuid:submission_id>/',
        payment_submission_detail,
        name='payment_submission_detail',
    ),
    path(
        'app/payments/submissions/<uuid:submission_id>/confirm/',
        confirm_payment_submission,
        name='confirm_payment_submission',
    ),
    path(
        'app/payments/submissions/<uuid:submission_id>/reject/',
        reject_payment_submission,
        name='reject_payment_submission',
    ),
    
    # Web App - Notifications
    path('app/notifications/', notifications_list, name='notifications_list'),
    path(
        'app/notifications/<uuid:notification_id>/resend/',
        resend_notification,
        name='resend_notification',
    ),

    # Tenant Portal
    path('tenant/login/', tenant_login_view, name='tenant_portal_login'),
    path('tenant/verify/', tenant_verify_view, name='tenant_portal_verify'),
    path('tenant/access/<str:token>/', tenant_magic_link_view, name='tenant_magic_link'),
    path('tenant/logout/', tenant_logout_view, name='tenant_portal_logout'),
    path('tenant/', tenant_dashboard_view, name='tenant_portal_dashboard'),
    path(
        'tenant/payments/submit/',
        tenant_payment_submission_create_view,
        name='tenant_payment_submission_create',
    ),
    path(
        'tenant/payments/submissions/<uuid:submission_id>/',
        tenant_payment_submission_detail_view,
        name='tenant_payment_submission_detail',
    ),
    path('tenant/complaints/new/', tenant_complaint_create_view, name='tenant_complaint_create'),
    path('tenant/complaints/<uuid:complaint_id>/', tenant_complaint_detail_view, name='tenant_complaint_detail'),

    # GraphQL API
    path(
        'graphql/',
        AuthenticatedGraphQLView.as_view(graphiql=settings.DEBUG),
        name='graphql',
    ),
]

# Debug toolbar (development only)
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns
    urlpatterns += staticfiles_urlpatterns()
