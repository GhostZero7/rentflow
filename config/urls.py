from django.contrib import admin
from core.views import LandingPageView
from django.urls import path, include
from django.conf import settings
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.properties.views import PropertyViewSet, UnitViewSet
from apps.tenants.views import TenantViewSet, LeaseViewSet
from apps.payments.views import RentScheduleViewSet, DashboardViewSet
from apps.notifications.views import NotificationViewSet
from apps.users.views import LandlordProfileView

# Web views
from apps.users.web_views import dashboard_view, login_view, logout_view
from apps.properties.web_views import (
    properties_list, property_detail, property_create, unit_create
)
from apps.tenants.web_views import (
    tenants_list, tenant_detail, tenant_create, lease_create, lease_terminate
)
from apps.payments.web_views import (
    payments_list, record_payment, payment_detail
)
from apps.notifications.web_views import notifications_list

router = DefaultRouter()
router.register(r'properties', PropertyViewSet, basename='property')
router.register(r'units', UnitViewSet, basename='unit')
router.register(r'tenants', TenantViewSet, basename='tenant')
router.register(r'leases', LeaseViewSet, basename='lease')
router.register(r'rent-schedules', RentScheduleViewSet, basename='rent-schedule')
router.register(r'dashboard', DashboardViewSet, basename='dashboard')
router.register(r'notifications', NotificationViewSet, basename='notification')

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
    
    # Web App - Notifications
    path('app/notifications/', notifications_list, name='notifications_list'),

    # Auth API
    path('api/v1/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/auth/profile/', LandlordProfileView.as_view(), name='landlord_profile'),

    # API
    path('api/v1/', include(router.urls)),

    # Docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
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
