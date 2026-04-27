from django.db import models
from dateutil.relativedelta import relativedelta
from core.models import BaseModel
from .utils import normalize_phone_number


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
    normalized_phone_number = models.CharField(max_length=20, unique=True, editable=False)
    national_id = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True, null=True)
    emergency_contact_name = models.CharField(max_length=200, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    phone_verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'tenants_tenant'
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        self.normalized_phone_number = normalize_phone_number(self.phone_number)
        super().save(*args, **kwargs)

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

    def get_open_schedules(self):
        from apps.payments.models import RentSchedule
        return RentSchedule.objects.filter(
            lease__tenant=self,
            status__in=[
                RentSchedule.Status.PENDING,
                RentSchedule.Status.LATE,
                RentSchedule.Status.PARTIALLY_PAID,
            ],
        ).select_related('lease__unit__property').order_by('due_date')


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

        # Never create a rent due date that falls before the lease actually starts.
        if current_date < self.start_date:
            current_date = current_date + relativedelta(months=1)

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


class TenantLoginCode(BaseModel):
    class Channel(models.TextChoices):
        WHATSAPP = 'WHATSAPP', 'WhatsApp'
        SMS = 'SMS', 'SMS'

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='login_codes'
    )
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    delivery_channel = models.CharField(
        max_length=20,
        choices=Channel.choices,
        default=Channel.WHATSAPP
    )

    class Meta:
        db_table = 'tenants_logincode'
        ordering = ['-created_at']

    def is_active(self):
        from django.utils import timezone
        return self.used_at is None and self.expires_at >= timezone.now()


class TenantComplaint(BaseModel):
    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        RESOLVED = 'RESOLVED', 'Resolved'

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='complaints'
    )
    lease = models.ForeignKey(
        Lease,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='complaints'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='tenant-complaints/', null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN
    )
    landlord_notes = models.TextField(blank=True)

    class Meta:
        db_table = 'tenants_complaint'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tenant.full_name}: {self.title}"
