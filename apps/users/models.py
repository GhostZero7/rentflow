from django.db import models
from django.contrib.auth import get_user_model
from core.models import BaseModel

User = get_user_model()


class Landlord(BaseModel):
    """
    Extends Django User with landlord-specific business data.
    Acts as the root aggregate — all data is scoped through landlord.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='landlord_profile'
    )
    business_name = models.CharField(max_length=200, blank=True)
    phone_number = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='Zambia')
    currency = models.CharField(max_length=10, default='ZMW')

    class Meta:
        db_table = 'users_landlord'
        verbose_name = 'Landlord'
        verbose_name_plural = 'Landlords'

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.business_name})"

    def get_all_properties(self):
        return self.properties.all()

    def get_active_leases_count(self):
        from apps.tenants.models import Lease
        return Lease.objects.filter(
            unit__property__landlord=self,
            status=Lease.Status.ACTIVE
        ).count()

    def get_dashboard_summary(self):
        from apps.properties.models import Unit
        from apps.payments.models import RentSchedule
        from django.utils import timezone

        now = timezone.now()
        units = Unit.objects.filter(property__landlord=self)
        schedules = RentSchedule.objects.filter(
            lease__unit__property__landlord=self,
            period_month=now.month,
            period_year=now.year
        )

        total_expected = sum(s.amount_due for s in schedules)
        total_collected = sum(s.amount_paid for s in schedules)

        return {
            'total_units': units.count(),
            'occupied_units': units.filter(status=Unit.Status.OCCUPIED).count(),
            'vacant_units': units.filter(status=Unit.Status.VACANT).count(),
            'active_leases': self.get_active_leases_count(),
            'paid_this_month': schedules.filter(status=RentSchedule.Status.PAID).count(),
            'pending_this_month': schedules.filter(status=RentSchedule.Status.PENDING).count(),
            'late_this_month': schedules.filter(status=RentSchedule.Status.LATE).count(),
            'total_expected_this_month': str(total_expected),
            'total_collected_this_month': str(total_collected),
        }
