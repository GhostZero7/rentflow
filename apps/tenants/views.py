from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from core.permissions import IsLandlord
from core.exceptions import (
    UnauthorizedAccessException,
    UnitAlreadyOccupiedException,
    LeaseAlreadyActiveException,
    TenantNotActiveException,
)
from .models import Tenant, Lease
from .serializers import (
    TenantSerializer, TenantCreateSerializer,
    LeaseSerializer, LeaseCreateSerializer
)
from .services import TenantService, LeaseService


class TenantViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def list(self, request):
        tenants = Tenant.objects.filter(landlord=self.get_landlord())
        # Optional filter: ?active=true
        active_filter = request.query_params.get('active')
        if active_filter is not None:
            tenants = tenants.filter(is_active=active_filter.lower() == 'true')
        serializer = TenantSerializer(tenants, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = TenantCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tenant = TenantService.create_tenant(
            self.get_landlord(), serializer.validated_data
        )
        return Response(
            TenantSerializer(tenant).data,
            status=status.HTTP_201_CREATED
        )

    def retrieve(self, request, pk=None):
        try:
            tenant = Tenant.objects.get(id=pk, landlord=self.get_landlord())
        except Tenant.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(TenantSerializer(tenant).data)

    def partial_update(self, request, pk=None):
        try:
            tenant = TenantService.update_tenant(
                self.get_landlord(), pk, request.data
            )
            return Response(TenantSerializer(tenant).data)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        try:
            tenant = TenantService.deactivate_tenant(self.get_landlord(), pk)
            return Response(TenantSerializer(tenant).data)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'], url_path='payment-history')
    def payment_history(self, request, pk=None):
        try:
            tenant = Tenant.objects.get(id=pk, landlord=self.get_landlord())
        except Tenant.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        from apps.payments.serializers import PaymentSerializer
        payments = tenant.get_payment_history()
        return Response(PaymentSerializer(payments, many=True).data)


class LeaseViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def list(self, request):
        leases = Lease.objects.filter(
            unit__property__landlord=self.get_landlord()
        ).select_related('tenant', 'unit__property')
        status_filter = request.query_params.get('status')
        if status_filter:
            leases = leases.filter(status=status_filter.upper())
        serializer = LeaseSerializer(leases, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = LeaseCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            lease = LeaseService.create_lease(
                self.get_landlord(), serializer.validated_data
            )
            return Response(
                LeaseSerializer(lease).data,
                status=status.HTTP_201_CREATED
            )
        except (UnitAlreadyOccupiedException, LeaseAlreadyActiveException,
                TenantNotActiveException) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def retrieve(self, request, pk=None):
        try:
            lease = Lease.objects.select_related(
                'tenant', 'unit__property'
            ).get(id=pk, unit__property__landlord=self.get_landlord())
        except Lease.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(LeaseSerializer(lease).data)

    @action(detail=True, methods=['post'], url_path='terminate')
    def terminate(self, request, pk=None):
        try:
            lease = LeaseService.terminate_lease(self.get_landlord(), pk)
            return Response(LeaseSerializer(lease).data)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)
