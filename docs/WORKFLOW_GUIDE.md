# RentFlow — Workflow Guide

## 🎯 Complete Workflow from Setup to Payment

This guide walks through the complete lifecycle of managing rental properties using RentFlow.

---

## 📋 Table of Contents

1. [Initial Setup](#1-initial-setup)
2. [Property & Unit Setup](#2-property--unit-setup)
3. [Tenant Onboarding](#3-tenant-onboarding)
4. [Lease Creation](#4-lease-creation)
5. [Payment Recording](#5-payment-recording)
6. [Automated Reminders](#6-automated-reminders)
7. [Lease Termination](#7-lease-termination)
8. [Dashboard Monitoring](#8-dashboard-monitoring)

---

## 1. Initial Setup

### Step 1.1: Landlord Registration

**Endpoint**: `POST /api/v1/auth/register/`

```json
{
  "username": "landlord1",
  "email": "landlord@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Banda",
  "business_name": "Banda Properties Ltd",
  "phone_number": "+260977123456",
  "country": "Zambia",
  "currency": "ZMW"
}
```

**Response**:
```json
{
  "id": "uuid-here",
  "user": {
    "username": "landlord1",
    "email": "landlord@example.com",
    "first_name": "John",
    "last_name": "Banda"
  },
  "business_name": "Banda Properties Ltd",
  "phone_number": "+260977123456",
  "country": "Zambia",
  "currency": "ZMW"
}
```

### Step 1.2: Obtain JWT Token

**Endpoint**: `POST /api/v1/auth/token/`

```json
{
  "username": "landlord1",
  "password": "SecurePass123!"
}
```

**Response**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Usage**: Include in all subsequent requests:
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

---

## 2. Property & Unit Setup

### Step 2.1: Create Property

**Endpoint**: `POST /api/v1/properties/`

```json
{
  "name": "Sunningdale Apartments",
  "address": "Plot 123, Sunningdale Road",
  "city": "Lusaka",
  "country": "Zambia"
}
```

**Response**:
```json
{
  "id": "prop-uuid-123",
  "name": "Sunningdale Apartments",
  "address": "Plot 123, Sunningdale Road",
  "city": "Lusaka",
  "country": "Zambia",
  "occupancy_rate": 0.0,
  "created_at": "2026-04-02T10:00:00Z"
}
```

### Step 2.2: Add Units to Property

**Endpoint**: `POST /api/v1/properties/{property_id}/units/`

```json
{
  "unit_number": "A1",
  "unit_type": "FLAT",
  "base_rent_amount": 3500.00
}
```

**Response**:
```json
{
  "id": "unit-uuid-456",
  "property": "prop-uuid-123",
  "unit_number": "A1",
  "unit_type": "FLAT",
  "status": "VACANT",
  "base_rent_amount": "3500.00"
}
```

**Repeat for multiple units**:
```json
// Unit A2
{"unit_number": "A2", "unit_type": "FLAT", "base_rent_amount": 3500.00}

// Unit B1
{"unit_number": "B1", "unit_type": "FLAT", "base_rent_amount": 4000.00}

// Unit B2
{"unit_number": "B2", "unit_type": "FLAT", "base_rent_amount": 4000.00}
```

### Step 2.3: View Property with Units

**Endpoint**: `GET /api/v1/properties/{property_id}/`

**Response**:
```json
{
  "id": "prop-uuid-123",
  "name": "Sunningdale Apartments",
  "address": "Plot 123, Sunningdale Road",
  "city": "Lusaka",
  "country": "Zambia",
  "occupancy_rate": 0.0,
  "units": [
    {
      "id": "unit-uuid-456",
      "unit_number": "A1",
      "unit_type": "FLAT",
      "status": "VACANT",
      "base_rent_amount": "3500.00"
    },
    // ... more units
  ]
}
```

---

## 3. Tenant Onboarding

### Step 3.1: Create Tenant

**Endpoint**: `POST /api/v1/tenants/`

```json
{
  "full_name": "Mary Mwansa",
  "phone_number": "+260966789012",
  "national_id": "123456/78/9",
  "email": "mary.mwansa@example.com",
  "emergency_contact_name": "Peter Mwansa",
  "emergency_contact_phone": "+260977654321"
}
```

**Response**:
```json
{
  "id": "tenant-uuid-789",
  "full_name": "Mary Mwansa",
  "phone_number": "+260966789012",
  "national_id": "123456/78/9",
  "email": "mary.mwansa@example.com",
  "emergency_contact_name": "Peter Mwansa",
  "emergency_contact_phone": "+260977654321",
  "is_active": true,
  "created_at": "2026-04-02T11:00:00Z"
}
```

### Step 3.2: List All Tenants

**Endpoint**: `GET /api/v1/tenants/`

**Response**:
```json
{
  "count": 1,
  "results": [
    {
      "id": "tenant-uuid-789",
      "full_name": "Mary Mwansa",
      "phone_number": "+260966789012",
      "is_active": true,
      "active_lease": null,
      "outstanding_balance": "0.00"
    }
  ]
}
```

---

## 4. Lease Creation

### Step 4.1: Create Lease

**Endpoint**: `POST /api/v1/leases/`

```json
{
  "unit_id": "unit-uuid-456",
  "tenant_id": "tenant-uuid-789",
  "rent_amount": 3500.00,
  "start_date": "2026-05-01",
  "end_date": "2027-04-30",
  "payment_day": 5,
  "deposit_amount": 7000.00
}
```

**What Happens Automatically**:
1. ✅ System validates unit is VACANT
2. ✅ System validates tenant is ACTIVE
3. ✅ System validates tenant has no other ACTIVE lease
4. ✅ Creates Lease record with status=ACTIVE
5. ✅ Marks Unit status as OCCUPIED
6. ✅ Generates 12 RentSchedule entries (May 2026 - April 2027)

**Response**:
```json
{
  "id": "lease-uuid-101",
  "unit": {
    "id": "unit-uuid-456",
    "unit_number": "A1",
    "property": {
      "name": "Sunningdale Apartments"
    }
  },
  "tenant": {
    "id": "tenant-uuid-789",
    "full_name": "Mary Mwansa",
    "phone_number": "+260966789012"
  },
  "rent_amount": "3500.00",
  "start_date": "2026-05-01",
  "end_date": "2027-04-30",
  "status": "ACTIVE",
  "payment_day": 5,
  "deposit_amount": "7000.00",
  "created_at": "2026-04-02T12:00:00Z"
}
```

### Step 4.2: View Generated Rent Schedules

**Endpoint**: `GET /api/v1/rent-schedules/?lease_id={lease_id}`

**Response**:
```json
{
  "count": 12,
  "results": [
    {
      "id": "schedule-uuid-201",
      "lease": "lease-uuid-101",
      "tenant_name": "Mary Mwansa",
      "unit_number": "A1",
      "property_name": "Sunningdale Apartments",
      "due_date": "2026-05-05",
      "amount_due": "3500.00",
      "amount_paid": "0.00",
      "status": "PENDING",
      "period_month": 5,
      "period_year": 2026,
      "outstanding_balance": "3500.00"
    },
    {
      "id": "schedule-uuid-202",
      "due_date": "2026-06-05",
      "amount_due": "3500.00",
      "status": "PENDING",
      "period_month": 6,
      "period_year": 2026
    },
    // ... 10 more months
  ]
}
```

---

## 5. Payment Recording

### Scenario: Tenant Pays via MTN MoMo

**Real-world flow**:
1. Tenant sends K3,500 via MTN MoMo to landlord's number
2. Landlord receives SMS: "You have received K3,500 from 0966789012. Ref: TXN987654"
3. Landlord logs into RentFlow and records the payment

### Step 5.1: Find the Rent Schedule

**Endpoint**: `GET /api/v1/rent-schedules/?month=5&year=2026&status=PENDING`

**Response**:
```json
{
  "results": [
    {
      "id": "schedule-uuid-201",
      "tenant_name": "Mary Mwansa",
      "unit_number": "A1",
      "due_date": "2026-05-05",
      "amount_due": "3500.00",
      "amount_paid": "0.00",
      "status": "PENDING",
      "outstanding_balance": "3500.00"
    }
  ]
}
```

### Step 5.2: Record Payment

**Endpoint**: `POST /api/v1/rent-schedules/record-payment/`

```json
{
  "rent_schedule_id": "schedule-uuid-201",
  "amount": 3500.00,
  "payment_date": "2026-05-03",
  "payment_method": "MTN_MOMO",
  "transaction_reference": "TXN987654",
  "notes": "Received via MTN MoMo"
}
```

**What Happens Automatically**:
1. ✅ Creates immutable Payment record
2. ✅ Updates RentSchedule.amount_paid = 3500.00
3. ✅ Updates RentSchedule.status = PAID
4. ✅ Triggers NotificationService
5. ✅ Sends WhatsApp confirmation to tenant
6. ✅ Creates Notification record

**Response**:
```json
{
  "id": "payment-uuid-301",
  "rent_schedule": "schedule-uuid-201",
  "amount": "3500.00",
  "payment_date": "2026-05-03",
  "payment_method": "MTN_MOMO",
  "transaction_reference": "TXN987654",
  "notes": "Received via MTN MoMo",
  "recorded_by": "landlord1",
  "created_at": "2026-05-03T14:30:00Z",
  "receipt": {
    "payment_id": "payment-uuid-301",
    "tenant_name": "Mary Mwansa",
    "unit": "A1",
    "property": "Sunningdale Apartments",
    "amount": "3500.00",
    "payment_method": "MTN MoMo",
    "transaction_reference": "TXN987654",
    "payment_date": "2026-05-03",
    "period": "5/2026"
  }
}
```

### Step 5.3: Verify Schedule Updated

**Endpoint**: `GET /api/v1/rent-schedules/{schedule_id}/`

**Response**:
```json
{
  "id": "schedule-uuid-201",
  "status": "PAID",
  "amount_due": "3500.00",
  "amount_paid": "3500.00",
  "outstanding_balance": "0.00",
  "payments": [
    {
      "id": "payment-uuid-301",
      "amount": "3500.00",
      "payment_date": "2026-05-03",
      "payment_method": "MTN_MOMO",
      "transaction_reference": "TXN987654"
    }
  ]
}
```

### Step 5.4: Partial Payment Example

**Scenario**: Tenant pays K2,000 out of K3,500

```json
{
  "rent_schedule_id": "schedule-uuid-202",
  "amount": 2000.00,
  "payment_date": "2026-06-03",
  "payment_method": "CASH"
}
```

**Result**:
- RentSchedule.amount_paid = 2000.00
- RentSchedule.status = PARTIALLY_PAID
- Outstanding balance = 1500.00
- No notification sent (only sent when fully paid)

**Later, tenant pays remaining K1,500**:
```json
{
  "rent_schedule_id": "schedule-uuid-202",
  "amount": 1500.00,
  "payment_date": "2026-06-10",
  "payment_method": "MTN_MOMO",
  "transaction_reference": "TXN123789"
}
```

**Result**:
- RentSchedule.amount_paid = 3500.00
- RentSchedule.status = PAID
- Outstanding balance = 0.00
- ✅ Payment confirmation sent

---

## 6. Automated Reminders

### Background Task: Mark Overdue Schedules

**Runs**: Daily at 1:00 AM (Celery Beat)

**Logic**:
```python
# Find all PENDING schedules where due_date < today
RentSchedule.objects.filter(
    status='PENDING',
    due_date__lt=today
).update(status='LATE')
```

**Example**:
- Schedule due: 2026-05-05
- Today: 2026-05-06
- Status changes: PENDING → LATE

### Background Task: Send Rent Due Reminders

**Runs**: Daily at 9:00 AM (Celery Beat)

**Logic**:
```python
# Find schedules due in 3 days
due_in_3_days = today + timedelta(days=3)
schedules = RentSchedule.objects.filter(
    status='PENDING',
    due_date=due_in_3_days
)

for schedule in schedules:
    NotificationService.send_rent_due_reminder(
        tenant=schedule.lease.tenant,
        rent_schedule=schedule
    )
```

**WhatsApp Message**:
```
Hello Mary Mwansa, this is a friendly reminder that your rent of 
ZMW 3500.00 for Sunningdale Apartments is due on 05 May 2026. 
Please pay via MTN MoMo, Airtel Money, or Zamtel. Thank you! 🏠
```

### Background Task: Send Late Payment Reminders

**Runs**: Daily at 9:00 AM (Celery Beat)

**Logic**:
```python
# Find all LATE schedules
schedules = RentSchedule.objects.filter(status='LATE')

for schedule in schedules:
    NotificationService.send_late_payment_reminder(
        tenant=schedule.lease.tenant,
        rent_schedule=schedule
    )
```

**WhatsApp Message**:
```
Hello Mary Mwansa, your rent payment of ZMW 3500.00 for 
Sunningdale Apartments is now overdue. Please arrange payment 
as soon as possible or contact your landlord. Thank you.
```

### View Notification Log

**Endpoint**: `GET /api/v1/notifications/`

**Response**:
```json
{
  "count": 3,
  "results": [
    {
      "id": "notif-uuid-401",
      "tenant": "Mary Mwansa",
      "notification_type": "PAYMENT_CONFIRMED",
      "channel": "WHATSAPP",
      "status": "SENT",
      "sent_at": "2026-05-03T14:30:15Z",
      "message": "Hello Mary Mwansa, we have received your rent payment..."
    },
    {
      "id": "notif-uuid-402",
      "tenant": "Mary Mwansa",
      "notification_type": "REMINDER_DUE",
      "channel": "WHATSAPP",
      "status": "SENT",
      "sent_at": "2026-05-02T09:00:00Z"
    },
    {
      "id": "notif-uuid-403",
      "tenant": "John Phiri",
      "notification_type": "REMINDER_LATE",
      "channel": "WHATSAPP",
      "status": "FAILED",
      "failure_reason": "Invalid phone number"
    }
  ]
}
```

---

## 7. Lease Termination

### Scenario: Tenant Moves Out

**Endpoint**: `POST /api/v1/leases/{lease_id}/terminate/`

**What Happens Automatically**:
1. ✅ Updates Lease.status = TERMINATED
2. ✅ Marks Unit.status = VACANT
3. ✅ Preserves all payment history
4. ✅ Preserves all rent schedules (for audit trail)

**Response**:
```json
{
  "id": "lease-uuid-101",
  "status": "TERMINATED",
  "unit": {
    "id": "unit-uuid-456",
    "unit_number": "A1",
    "status": "VACANT"
  },
  "tenant": {
    "full_name": "Mary Mwansa"
  },
  "terminated_at": "2026-12-01T10:00:00Z"
}
```

### After Termination

**Unit is now available**:
```json
GET /api/v1/properties/{property_id}/

{
  "occupancy_rate": 75.0,  // Decreased
  "units": [
    {
      "unit_number": "A1",
      "status": "VACANT"  // ✅ Available for new lease
    }
  ]
}
```

**Tenant can be assigned to new unit**:
- Tenant record remains active
- Can create new lease for different unit
- Payment history preserved

---

## 8. Dashboard Monitoring

### Step 8.1: View Dashboard Summary

**Endpoint**: `GET /api/v1/dashboard/`

**Response**:
```json
{
  "total_units": 20,
  "occupied_units": 18,
  "vacant_units": 2,
  "active_leases": 18,
  "paid_this_month": 15,
  "pending_this_month": 2,
  "late_this_month": 1,
  "total_expected_this_month": "70000.00",
  "total_collected_this_month": "63500.00",
  "collection_rate": 90.71
}
```

### Step 8.2: View Outstanding Payments

**Endpoint**: `GET /api/v1/rent-schedules/?status=LATE`

**Response**:
```json
{
  "results": [
    {
      "tenant_name": "John Phiri",
      "unit_number": "B3",
      "property_name": "Sunningdale Apartments",
      "due_date": "2026-04-05",
      "amount_due": "4000.00",
      "amount_paid": "0.00",
      "status": "LATE",
      "days_overdue": 28
    }
  ]
}
```

### Step 8.3: View Tenant Payment History

**Endpoint**: `GET /api/v1/tenants/{tenant_id}/payment-history/`

**Response**:
```json
{
  "tenant": {
    "full_name": "Mary Mwansa",
    "outstanding_balance": "0.00"
  },
  "payments": [
    {
      "payment_date": "2026-05-03",
      "amount": "3500.00",
      "payment_method": "MTN_MOMO",
      "period": "5/2026",
      "transaction_reference": "TXN987654"
    },
    {
      "payment_date": "2026-06-03",
      "amount": "2000.00",
      "payment_method": "CASH",
      "period": "6/2026"
    },
    {
      "payment_date": "2026-06-10",
      "amount": "1500.00",
      "payment_method": "MTN_MOMO",
      "period": "6/2026",
      "transaction_reference": "TXN123789"
    }
  ],
  "total_paid": "7000.00",
  "payment_count": 3
}
```

---

## 🔄 Complete Monthly Cycle

### Timeline Example: May 2026

| Date | Event | Action |
|------|-------|--------|
| May 1 | Lease starts | System generates 12 rent schedules |
| May 2 | 3 days before due | System sends REMINDER_DUE to tenant |
| May 3 | Tenant pays | Landlord records payment → PAYMENT_CONFIRMED sent |
| May 5 | Due date | Schedule remains PAID (no action needed) |
| May 6 | Day after due | If unpaid, system marks as LATE at 1 AM |
| May 6 | Late reminder | System sends REMINDER_LATE at 9 AM |
| May 7-31 | Daily reminders | System sends REMINDER_LATE daily until paid |

---

## 🎯 Best Practices

### For Landlords

1. **Record payments immediately** after receiving mobile money
2. **Include transaction reference** from mobile money SMS
3. **Check dashboard daily** to monitor collection rates
4. **Review notification log** to ensure tenants receive messages
5. **Terminate leases promptly** when tenants move out
6. **Keep tenant phone numbers updated** for notifications

### For System Administrators

1. **Monitor Celery tasks** to ensure reminders are sent
2. **Check notification failure rate** and investigate issues
3. **Review error logs** for payment recording failures
4. **Backup database daily** (payment records are immutable)
5. **Monitor API response times** for performance issues
6. **Keep WhatsApp API credentials** up to date

---

## 🚨 Common Issues & Solutions

### Issue 1: Cannot Create Lease
**Error**: "Unit is already occupied"
**Solution**: Terminate existing lease first, or choose a different unit

### Issue 2: Payment Not Updating Schedule
**Error**: "Rent schedule already paid"
**Solution**: Check if payment was already recorded. View payment history.

### Issue 3: Notifications Not Sending
**Error**: "Failed to send notification"
**Solution**: 
- Check tenant phone number format (+260...)
- Verify WhatsApp API credentials in .env
- Check notification log for failure_reason

### Issue 4: Tenant Has Outstanding Balance
**Solution**: 
- View payment history: `GET /api/v1/tenants/{id}/payment-history/`
- Check for LATE or PARTIALLY_PAID schedules
- Record missing payments

---

**Last Updated**: April 2026  
**Version**: 1.0.0
