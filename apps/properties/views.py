from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from core.permissions import IsLandlord
from core.exceptions import UnauthorizedAccessException
from .models import Property, Unit
from .serializers import (
    PropertySerializer, PropertyCreateSerializer,
    UnitSerializer, UnitCreateSerializer
)
from .services import PropertyService


class PropertyViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def list(self, request):
        properties = Property.objects.filter(
            landlord=self.get_landlord()
        ).prefetch_related('units')
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = PropertyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        prop = PropertyService.create_property(
            self.get_landlord(), serializer.validated_data
        )
        return Response(
            PropertySerializer(prop).data,
            status=status.HTTP_201_CREATED
        )

    def retrieve(self, request, pk=None):
        try:
            prop = Property.objects.prefetch_related('units').get(
                id=pk, landlord=self.get_landlord()
            )
        except Property.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(PropertySerializer(prop).data)

    def partial_update(self, request, pk=None):
        try:
            prop = PropertyService.update_property(
                self.get_landlord(), pk, request.data
            )
            return Response(PropertySerializer(prop).data)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def destroy(self, request, pk=None):
        try:
            PropertyService.delete_property(self.get_landlord(), pk)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], url_path='units')
    def add_unit(self, request, pk=None):
        serializer = UnitCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            unit = PropertyService.create_unit(
                self.get_landlord(), pk, serializer.validated_data
            )
            return Response(
                UnitSerializer(unit).data,
                status=status.HTTP_201_CREATED
            )
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)


class UnitViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def retrieve(self, request, pk=None):
        try:
            unit = Unit.objects.get(id=pk, property__landlord=self.get_landlord())
        except Unit.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(UnitSerializer(unit).data)

    def partial_update(self, request, pk=None):
        try:
            unit = PropertyService.update_unit(
                self.get_landlord(), pk, request.data
            )
            return Response(UnitSerializer(unit).data)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def destroy(self, request, pk=None):
        try:
            PropertyService.delete_unit(self.get_landlord(), pk)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)
