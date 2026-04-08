#!/usr/bin/env python
"""
Load mockup data for RentFlow application
Run: python load_mockup_data.py
"""
import os
import sys
import django
from datetime import date, timedelta
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from apps.users.models import Landlord
from apps.properties.models import Property, Unit
from apps.tenants.models import Tenant, Lease
from apps.payments.models import RentSchedule, Payment
from django.utils import timezone

User = get_user_model()

def create_mockup_data():
    print("🏗️  Loading mockup data for RentFlow...")
    
    # Get or create admin user
    try:
        user = User.objects.get(username='admin')
        landlord = user.landlord_profile
        print(f"✅ Using existing admin user: {user.username}")
    except User.DoesNotExist:
        print("❌ Admin user not found. Please run setup_db.py first.")
        return
    
    # Create Properties
    print("\n📍 Creating properties...")
    property1 = Property.objects.create(
        landlord=landlord,
        name="Sunset Apartments",
        address="123 Sunset Boulevard",
        city="Lusaka",
        country="Zambia"
    )
    print(f"   ✓ Created: {property1.name}")
    
    property2 = Property.objects.create(
        landlord=landlord,
        name="Green Valley Residences",
        address="456 Valley Road",
        city="Lusaka",
        country="Zambia"
    )
    print(f"   ✓ Created: {property2.name}")
    
    # Create Units for Property 1
    print("\n🏠 Creating units...")
    units_p1 = [
        Unit.objects.create(
            property=property1,
            unit_number="101",
            unit_type=Unit.UnitType.ROOM,
            base_rent_amount=Decimal("2500.00"),
            status=Unit.Status.VACANT
        ),
        Unit.objects.create(
            property=property1,
            unit_number="102",
            unit_type=Unit.UnitType.FLAT,
            base_rent_amount=Decimal("3500.00"),
            status=Unit.Status.VACANT
        ),
        Unit.objects.create(
            property=property1,
            unit_number="103",
            unit_type=Unit.UnitType.FLAT,
            base_rent_amount=Decimal("3500.00"),
            status=Unit.Status.VACANT
        ),
        Unit.objects.create(
            property=property1,
            unit_number="201",
            unit_type=Unit.UnitType.HOUSE,
            base_rent_amount=Decimal("4500.00"),
            status=Unit.Status.VACANT
        ),
    ]
    
    # Create Units for Property 2
    units_p2 = [
        Unit.objects.create(
            property=property2,
            unit_number="A1",
            unit_type=Unit.UnitType.ROOM,
            base_rent_amount=Decimal("1800.00"),
            status=Unit.Status.VACANT
        ),
        Unit.objects.create(
            property=property2,
            unit_number="A2",
            unit_type=Unit.UnitType.FLAT,
            base_rent_amount=Decimal("2800.00"),
            status=Unit.Status.VACANT
        ),
        Unit.objects.create(
            property=property2,
            unit_number="B1",
            unit_type=Unit.UnitType.HOUSE,
            base_rent_amount=Decimal("3800.00"),
            status=Unit.Status.VACANT
        ),
    ]
    print(f"   ✓ Created {len(units_p1) + len(units_p2)} units")
    
    # Create Tenants
    print("\n👥 Creating tenants...")
    tenants_data = [
        {
            "full_name": "John Mwansa",
            "phone_number": "+260977123456",
            "email": "john.mwansa@email.com",
            "national_id": "123456/78/1",
            "emergency_contact_name": "Mary Mwansa",
            "emergency_contact_phone": "+260977654321"
        },
        {
            "full_name": "Sarah Banda",
            "phone_number": "+260966234567",
            "email": "sarah.banda@email.com",
            "national_id": "234567/89/1",
            "emergency_contact_name": "Peter Banda",
            "emergency_contact_phone": "+260966765432"
        },
        {
            "full_name": "David Phiri",
            "phone_number": "+260955345678",
            "email": "david.phiri@email.com",
            "national_id": "345678/90/1",
            "emergency_contact_name": "Grace Phiri",
            "emergency_contact_phone": "+260955876543"
        },
        {
            "full_name": "Grace Tembo",
            "phone_number": "+260977456789",
            "email": "grace.tembo@email.com",
            "national_id": "456789/01/1",
            "emergency_contact_name": "James Tembo",
            "emergency_contact_phone": "+260977987654"
        },
        {
            "full_name": "Michael Zulu",
            "phone_number": "+260966567890",
            "email": "michael.zulu@email.com",
            "national_id": "567890/12/1",
            "emergency_contact_name": "Ruth Zulu",
            "emergency_contact_phone": "+260966098765"
        },
    ]
    
    tenants = []
    for tenant_data in tenants_data:
        tenant = Tenant.objects.create(landlord=landlord, **tenant_data)
        tenants.append(tenant)
        print(f"   ✓ Created: {tenant.full_name}")
    
    # Create Leases
    print("\n📝 Creating leases...")
    today = timezone.now().date()
    
    # Lease 1: John Mwansa - Unit 101 (Started 3 months ago)
    lease1 = Lease.objects.create(
        unit=units_p1[0],
        tenant=tenants[0],
        rent_amount=Decimal("2500.00"),
        start_date=today - timedelta(days=90),
        end_date=today + timedelta(days=275),
        payment_day=5,
        deposit_amount=Decimal("2500.00"),
        status=Lease.Status.ACTIVE
    )
    units_p1[0].status = Unit.Status.OCCUPIED
    units_p1[0].save()
    print(f"   ✓ {tenants[0].full_name} → {units_p1[0].property.name} Unit {units_p1[0].unit_number}")
    
    # Lease 2: Sarah Banda - Unit 102 (Started 2 months ago)
    lease2 = Lease.objects.create(
        unit=units_p1[1],
        tenant=tenants[1],
        rent_amount=Decimal("3500.00"),
        start_date=today - timedelta(days=60),
        end_date=today + timedelta(days=305),
        payment_day=1,
        deposit_amount=Decimal("3500.00"),
        status=Lease.Status.ACTIVE
    )
    units_p1[1].status = Unit.Status.OCCUPIED
    units_p1[1].save()
    print(f"   ✓ {tenants[1].full_name} → {units_p1[1].property.name} Unit {units_p1[1].unit_number}")
    
    # Lease 3: David Phiri - Unit 201 (Started 1 month ago)
    lease3 = Lease.objects.create(
        unit=units_p1[3],
        tenant=tenants[2],
        rent_amount=Decimal("4500.00"),
        start_date=today - timedelta(days=30),
        end_date=today + timedelta(days=335),
        payment_day=10,
        deposit_amount=Decimal("4500.00"),
        status=Lease.Status.ACTIVE
    )
    units_p1[3].status = Unit.Status.OCCUPIED
    units_p1[3].save()
    print(f"   ✓ {tenants[2].full_name} → {units_p1[3].property.name} Unit {units_p1[3].unit_number}")
    
    # Lease 4: Grace Tembo - Unit A1 (Started 2 months ago)
    lease4 = Lease.objects.create(
        unit=units_p2[0],
        tenant=tenants[3],
        rent_amount=Decimal("1800.00"),
        start_date=today - timedelta(days=60),
        end_date=today + timedelta(days=305),
        payment_day=15,
        deposit_amount=Decimal("1800.00"),
        status=Lease.Status.ACTIVE
    )
    units_p2[0].status = Unit.Status.OCCUPIED
    units_p2[0].save()
    print(f"   ✓ {tenants[3].full_name} → {units_p2[0].property.name} Unit {units_p2[0].unit_number}")
    
    # Lease 5: Michael Zulu - Unit B1 (Started 1 month ago)
    lease5 = Lease.objects.create(
        unit=units_p2[2],
        tenant=tenants[4],
        rent_amount=Decimal("3800.00"),
        start_date=today - timedelta(days=30),
        end_date=None,  # Month-to-month
        payment_day=20,
        deposit_amount=Decimal("3800.00"),
        status=Lease.Status.ACTIVE
    )
    units_p2[2].status = Unit.Status.OCCUPIED
    units_p2[2].save()
    print(f"   ✓ {tenants[4].full_name} → {units_p2[2].property.name} Unit {units_p2[2].unit_number}")
    
    # Create Rent Schedules (automatically created by lease service, but we'll add some manually for demo)
    print("\n💰 Creating rent schedules and payments...")
    
    # Get current month/year
    current_month = today.month
    current_year = today.year
    
    # Previous month
    prev_month = current_month - 1 if current_month > 1 else 12
    prev_year = current_year if current_month > 1 else current_year - 1
    
    # Create schedules for previous month (all paid)
    schedules_prev = []
    for lease in [lease1, lease2, lease3, lease4, lease5]:
        schedule = RentSchedule.objects.create(
            lease=lease,
            period_month=prev_month,
            period_year=prev_year,
            due_date=date(prev_year, prev_month, lease.payment_day),
            amount_due=lease.rent_amount,
            amount_paid=lease.rent_amount,
            status=RentSchedule.Status.PAID
        )
        schedules_prev.append(schedule)
        
        # Create payment for this schedule
        Payment.objects.create(
            rent_schedule=schedule,
            amount=lease.rent_amount,
            payment_date=date(prev_year, prev_month, lease.payment_day),
            payment_method=Payment.Method.MTN_MOMO,
            transaction_reference=f"TXN{schedule.id.hex[:8].upper()}",
            notes="Payment received on time",
            recorded_by=user
        )
    
    print(f"   ✓ Created {len(schedules_prev)} schedules for previous month (all paid)")
    
    # Create schedules for current month (mixed status)
    schedules_current = []
    
    # Lease 1 - Paid
    schedule1 = RentSchedule.objects.create(
        lease=lease1,
        period_month=current_month,
        period_year=current_year,
        due_date=date(current_year, current_month, lease1.payment_day),
        amount_due=lease1.rent_amount,
        amount_paid=lease1.rent_amount,
        status=RentSchedule.Status.PAID
    )
    Payment.objects.create(
        rent_schedule=schedule1,
        amount=lease1.rent_amount,
        payment_date=date(current_year, current_month, lease1.payment_day),
        payment_method=Payment.Method.MTN_MOMO,
        transaction_reference="MM123456789",
        notes="Paid via MTN Mobile Money",
        recorded_by=user
    )
    schedules_current.append(schedule1)
    
    # Lease 2 - Partially Paid
    schedule2 = RentSchedule.objects.create(
        lease=lease2,
        period_month=current_month,
        period_year=current_year,
        due_date=date(current_year, current_month, lease2.payment_day),
        amount_due=lease2.rent_amount,
        amount_paid=Decimal("2000.00"),
        status=RentSchedule.Status.PARTIALLY_PAID
    )
    Payment.objects.create(
        rent_schedule=schedule2,
        amount=Decimal("2000.00"),
        payment_date=date(current_year, current_month, lease2.payment_day + 2),
        payment_method=Payment.Method.CASH,
        notes="Partial payment - balance pending",
        recorded_by=user
    )
    schedules_current.append(schedule2)
    
    # Lease 3 - Pending (due soon)
    schedule3 = RentSchedule.objects.create(
        lease=lease3,
        period_month=current_month,
        period_year=current_year,
        due_date=date(current_year, current_month, lease3.payment_day),
        amount_due=lease3.rent_amount,
        status=RentSchedule.Status.PENDING
    )
    schedules_current.append(schedule3)
    
    # Lease 4 - Late
    schedule4 = RentSchedule.objects.create(
        lease=lease4,
        period_month=current_month,
        period_year=current_year,
        due_date=date(current_year, current_month, lease4.payment_day) - timedelta(days=5),
        amount_due=lease4.rent_amount,
        status=RentSchedule.Status.LATE
    )
    schedules_current.append(schedule4)
    
    # Lease 5 - Pending
    schedule5 = RentSchedule.objects.create(
        lease=lease5,
        period_month=current_month,
        period_year=current_year,
        due_date=date(current_year, current_month, lease5.payment_day),
        amount_due=lease5.rent_amount,
        status=RentSchedule.Status.PENDING
    )
    schedules_current.append(schedule5)
    
    print(f"   ✓ Created {len(schedules_current)} schedules for current month")
    print(f"     - 1 paid, 1 partial, 2 pending, 1 late")
    
    print("\n✅ Mockup data loaded successfully!")
    print("\n📊 Summary:")
    print(f"   Properties: {Property.objects.count()}")
    print(f"   Units: {Unit.objects.count()} ({Unit.objects.filter(status='OCCUPIED').count()} occupied)")
    print(f"   Tenants: {Tenant.objects.count()}")
    print(f"   Active Leases: {Lease.objects.filter(status='ACTIVE').count()}")
    print(f"   Rent Schedules: {RentSchedule.objects.count()}")
    print(f"   Payments: {Payment.objects.count()}")
    print("\n🌐 Access the app at: http://localhost:8000/app/")
    print(f"   Username: admin")
    print(f"   Password: admin123")

if __name__ == '__main__':
    create_mockup_data()
