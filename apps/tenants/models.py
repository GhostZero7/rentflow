from django.db import models
from dateutil.relativedelta import relativedelta
from core.models import BaseModel


class Tenant(BaseModel):
    """
    A person renting from a landlord.
    Scoped to landlord — a landlord cannot see other landlords' tenants.
    """

    landlord = models.ForeignKey(
        'users.Landlord',
        on_delete=models.CASCADE,
        related_name='tenants'
    )
    full_name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=20)
    national_id = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True, null=True)
    emergency_contact_name = models.CharField(max_length=200, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'tenants_tenant'
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

    def get_active_lease(self):
        return self.leases.filter(status=Lease.Status.ACTIVE).first()

    def get_outstanding_balance(self):
        from apps.payments.models import RentSchedule
        schedules = RentSchedule.objects.filter(
            lease__tenant=self,
            status__in=[
                RentSchedule.Status.PENDING,
                RentSchedule.Status.LATE,
                RentSchedule.Status.PARTIALLY_PAID,
            ]
        )
        return sum(s.outstanding_balance() for s in schedules)

    def get_payment_history(self):
        from apps.payments.models import Payment
        return Payment.objects.filter(
            rent_schedule__lease__tenant=self
        ).order_by('-payment_date')


class Lease(BaseModel):
    """
    Contractual link between a Tenant and a Unit.
    Generates RentSchedule entries upon activation.
    Only one ACTIVE lease per unit at a time (enforced at service layer).
    """

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        EXPIRED = 'EXPIRED', 'Expired'
        TERMINATED = 'TERMINATED', 'Terminated'

    unit = models.ForeignKey(
        'properties.Unit',
        on_delete=models.PROTECT,
        related_name='leases'
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
        related_name='leases'
    )
    rent_amount = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    payment_day = models.PositiveSmallIntegerField(default=1)
    deposit_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )

    class Meta:
        db_table = 'tenants_lease'
        ordering = ['-start_date']

    def __str__(self):
        return f"Lease: {self.tenant.full_name} @ Unit {self.unit.unit_number}"

    def is_active(self) -> bool:
        return self.status == self.Status.ACTIVE

    def terminate(self):
        """Terminates lease and frees the unit."""
        self.status = self.Status.TERMINATED
        self.save(update_fields=['status', 'updated_at'])
        self.unit.mark_vacant()

    def generate_rent_schedules(self, months: int = 12):
        """
        Generates monthly RentSchedule entries for this lease.
        Idempotent — skips months that already have a schedule.
        """
        from apps.payments.models import RentSchedule

        schedules_created = []

        # Start from the payment day of the start month
        try:
            current_date = self.start_date.replace(day=self.payment_day)
        except ValueError:
            # Handle months with fewer days (e.g., payment_day=31 in February)
            import calendar
            last_day = calendar.monthrange(
                self.start_date.year, self.start_date.month
            )[1]
            current_date = self.start_date.replace(day=min(self.payment_day, last_day))

        for _ in range(months):
            _, created = RentSchedule.objects.get_or_create(
                lease=self,
                period_month=current_date.month,
                period_year=current_date.year,
                defaults={
                    'due_date': current_date,
                    'amount_due': self.rent_amount,
                    'status': RentSchedule.Status.PENDING,
                }
            )
            if created:
                schedules_created.append(current_date)
            current_date = current_date + relativedelta(months=1)

        return schedules_created
