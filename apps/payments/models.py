from django.db import models
from django.utils import timezone
from core.models import BaseModel
from core.exceptions import RentScheduleAlreadyPaidException, InvalidPaymentAmountException


class RentSchedule(BaseModel):
    """
    Represents what a tenant owes for a given month.
    Created by LeaseService when a lease is activated.
    """

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PAID = 'PAID', 'Paid'
        LATE = 'LATE', 'Late'
        PARTIALLY_PAID = 'PARTIALLY_PAID', 'Partially Paid'
        WAIVED = 'WAIVED', 'Waived'

    lease = models.ForeignKey(
        'tenants.Lease',
        on_delete=models.PROTECT,
        related_name='rent_schedules'
    )
    due_date = models.DateField()
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    period_month = models.PositiveSmallIntegerField()
    period_year = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'payments_rentschedule'
        unique_together = [('lease', 'period_month', 'period_year')]
        ordering = ['-period_year', '-period_month']

    def __str__(self):
        return (
            f"{self.lease.tenant.full_name} — "
            f"{self.period_month}/{self.period_year} — {self.status}"
        )

    def outstanding_balance(self):
        return max(self.amount_due - self.amount_paid, 0)

    def is_overdue(self) -> bool:
        return (
            self.due_date < timezone.now().date()
            and self.status in [self.Status.PENDING, self.Status.PARTIALLY_PAID]
        )

    def mark_paid(self, amount):
        """Records payment amount and updates status."""
        if self.status == self.Status.PAID:
            raise RentScheduleAlreadyPaidException(
                f"Rent schedule for {self.period_month}/{self.period_year} is already paid."
            )
        if amount <= 0:
            raise InvalidPaymentAmountException("Payment amount must be positive.")

        self.amount_paid += amount
        if self.amount_paid >= self.amount_due:
            self.amount_paid = self.amount_due  # cap at due — no overpayment on record
            self.status = self.Status.PAID
        else:
            self.status = self.Status.PARTIALLY_PAID
        self.save(update_fields=['amount_paid', 'status', 'updated_at'])

    def mark_late(self):
        if self.status == self.Status.PENDING:
            self.status = self.Status.LATE
            self.save(update_fields=['status', 'updated_at'])

    def waive(self):
        self.status = self.Status.WAIVED
        self.save(update_fields=['status', 'updated_at'])


class Payment(BaseModel):
    """
    Immutable record of money received.
    Created by PaymentService. Never deleted — audit trail.
    """

    class Method(models.TextChoices):
        MTN_MOMO = 'MTN_MOMO', 'MTN MoMo'
        AIRTEL_MONEY = 'AIRTEL_MONEY', 'Airtel Money'
        ZAMTEL = 'ZAMTEL', 'Zamtel Kwacha'
        CASH = 'CASH', 'Cash'
        OTHER = 'OTHER', 'Other'

    rent_schedule = models.ForeignKey(
        RentSchedule,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(
        max_length=20,
        choices=Method.choices,
        default=Method.MTN_MOMO
    )
    transaction_reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        'auth.User',
        on_delete=models.PROTECT,
        related_name='recorded_payments'
    )

    class Meta:
        db_table = 'payments_payment'
        ordering = ['-payment_date', '-created_at']

    def __str__(self):
        return f"Payment {self.amount} via {self.payment_method} on {self.payment_date}"

    def get_receipt_data(self) -> dict:
        return {
            'payment_id': str(self.id),
            'tenant_name': self.rent_schedule.lease.tenant.full_name,
            'unit': self.rent_schedule.lease.unit.unit_number,
            'property': self.rent_schedule.lease.unit.property.name,
            'amount': str(self.amount),
            'payment_method': self.get_payment_method_display(),
            'transaction_reference': self.transaction_reference,
            'payment_date': self.payment_date.isoformat(),
            'period': f"{self.rent_schedule.period_month}/{self.rent_schedule.period_year}",
        }


class PaymentSubmission(BaseModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Review'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        REJECTED = 'REJECTED', 'Rejected'

    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='payment_submissions'
    )
    lease = models.ForeignKey(
        'tenants.Lease',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payment_submissions'
    )
    suggested_rent_schedule = models.ForeignKey(
        RentSchedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payment_submissions'
    )
    payment = models.OneToOneField(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submission'
    )
    raw_message = models.TextField()
    parsed_provider = models.CharField(max_length=100)
    parsed_amount = models.DecimalField(max_digits=12, decimal_places=2)
    parsed_sender_phone = models.CharField(max_length=20)
    transaction_reference = models.CharField(max_length=100)
    payment_method = models.CharField(
        max_length=20,
        choices=Payment.Method.choices,
        default=Payment.Method.OTHER
    )
    screenshot = models.ImageField(
        upload_to='payment-submissions/',
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    landlord_notes = models.TextField(blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payments_submission'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tenant.full_name} - {self.transaction_reference} [{self.status}]"
