from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

from core.permissions import IsLandlord
from core.exceptions import (
    RentScheduleAlreadyPaidException,
    InvalidPaymentAmountException,
    UnauthorizedAccessException,
)
from .models import RentSchedule
from .serializers import RentScheduleSerializer, RecordPaymentSerializer
from .services import PaymentService, RentScheduleService


class RentScheduleViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def get_landlord(self):
        return self.request.user.landlord_profile

    def list(self, request):
        """
        List rent schedules. Supports query params:
          ?month=3&year=2026&status=LATE
        """
        now = timezone.now()
        month = int(request.query_params.get('month', now.month))
        year = int(request.query_params.get('year', now.year))
        status_filter = request.query_params.get('status')

        schedules = RentScheduleService.get_schedules_for_month(
            self.get_landlord(), month, year
        )
        if status_filter:
            schedules = schedules.filter(status=status_filter.upper())

        serializer = RentScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            schedule = RentSchedule.objects.select_related(
                'lease__tenant', 'lease__unit__property'
            ).prefetch_related('payments').get(
                id=pk,
                lease__unit__property__landlord=self.get_landlord()
            )
        except RentSchedule.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(RentScheduleSerializer(schedule).data)

    @action(detail=False, methods=['post'], url_path='record-payment')
    def record_payment(self, request):
        serializer = RecordPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment_service = PaymentService()
        try:
            payment = payment_service.record_payment(
                self.get_landlord(),
                serializer.validated_data
            )
            return Response(
                {
                    'message': 'Payment recorded successfully.',
                    'payment_id': str(payment.id),
                    'receipt': payment.get_receipt_data(),
                },
                status=status.HTTP_201_CREATED
            )
        except RentScheduleAlreadyPaidException as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except InvalidPaymentAmountException as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except UnauthorizedAccessException:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], url_path='waive')
    def waive(self, request, pk=None):
        try:
            schedule = RentSchedule.objects.get(
                id=pk,
                lease__unit__property__landlord=self.get_landlord()
            )
            schedule.waive()
            return Response({'message': 'Rent schedule waived.'})
        except RentSchedule.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)


class DashboardViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsLandlord]

    def list(self, request):
        landlord = request.user.landlord_profile
        summary = landlord.get_dashboard_summary()

        # Also return this month's outstanding schedules
        now = timezone.now()
        from .serializers import RentScheduleSerializer
        outstanding = RentScheduleService.get_schedules_for_month(
            landlord, now.month, now.year
        ).filter(status__in=[RentSchedule.Status.PENDING, RentSchedule.Status.LATE])

        return Response({
            **summary,
            'outstanding_schedules': RentScheduleSerializer(outstanding, many=True).data,
        })
