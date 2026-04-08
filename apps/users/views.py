from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import LandlordSerializer, LandlordUpdateSerializer, RegisterSerializer
from core.permissions import IsLandlord


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        landlord = serializer.save()
        return Response(
            LandlordSerializer(landlord).data,
            status=status.HTTP_201_CREATED
        )


class LandlordProfileView(APIView):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get(self, request):
        serializer = LandlordSerializer(request.user.landlord_profile)
        return Response(serializer.data)

    def patch(self, request):
        landlord = request.user.landlord_profile
        serializer = LandlordUpdateSerializer(
            landlord, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(LandlordSerializer(landlord).data)
