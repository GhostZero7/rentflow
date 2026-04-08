from django.db import models
from core.models import BaseModel


class Property(BaseModel):
    """A physical property containing multiple rental units."""

    landlord = models.ForeignKey(
        'users.Landlord',
        on_delete=models.CASCADE,
        related_name='properties'
    )
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='Zambia')

    class Meta:
        db_table = 'properties_property'
        verbose_name_plural = 'Properties'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} — {self.city}"

    def get_occupancy_rate(self) -> float:
        total = self.units.count()
        if total == 0:
            return 0.0
        occupied = self.units.filter(status=Unit.Status.OCCUPIED).count()
        return round((occupied / total) * 100, 2)

    def get_vacant_units(self):
        return self.units.filter(status=Unit.Status.VACANT)


class Unit(BaseModel):
    """A single rentable space within a property."""

    class Status(models.TextChoices):
        VACANT = 'VACANT', 'Vacant'
        OCCUPIED = 'OCCUPIED', 'Occupied'

    class UnitType(models.TextChoices):
        ROOM = 'ROOM', 'Room'
        FLAT = 'FLAT', 'Flat'
        HOUSE = 'HOUSE', 'House'
        COMMERCIAL = 'COMMERCIAL', 'Commercial'

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='units'
    )
    unit_number = models.CharField(max_length=50)
    unit_type = models.CharField(
        max_length=20,
        choices=UnitType.choices,
        default=UnitType.FLAT
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.VACANT
    )
    base_rent_amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'properties_unit'
        unique_together = [('property', 'unit_number')]
        ordering = ['unit_number']

    def __str__(self):
        return f"Unit {self.unit_number} — {self.property.name}"

    def is_vacant(self) -> bool:
        return self.status == self.Status.VACANT

    def mark_occupied(self):
        self.status = self.Status.OCCUPIED
        self.save(update_fields=['status', 'updated_at'])

    def mark_vacant(self):
        self.status = self.Status.VACANT
        self.save(update_fields=['status', 'updated_at'])

    def get_active_lease(self):
        return self.leases.filter(status='ACTIVE').first()

    def get_current_tenant(self):
        lease = self.get_active_lease()
        return lease.tenant if lease else None
