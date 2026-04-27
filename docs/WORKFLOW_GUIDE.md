# RentFlow - Workflow Guide

## Complete Workflow with GraphQL

This guide walks through the main landlord workflow using RentFlow's GraphQL API at `POST /graphql/`.

---

## Authentication

### Obtain JWT tokens

```graphql
mutation Login {
  obtainTokenPair(username: "landlord1", password: "SecurePass123!") {
    auth {
      access
      refresh
    }
  }
}
```

Use the returned access token in later requests:

```http
Authorization: Bearer <access-token>
```

### Register a landlord

```graphql
mutation RegisterLandlord {
  registerLandlord(
    input: {
      username: "landlord1"
      email: "landlord@example.com"
      password: "SecurePass123!"
      firstName: "John"
      lastName: "Banda"
      businessName: "Banda Properties Ltd"
      phoneNumber: "+260977123456"
      country: "Zambia"
      currency: "ZMW"
    }
  ) {
    landlord {
      id
      fullName
      businessName
      phoneNumber
      country
      currency
    }
  }
}
```

---

## Property And Unit Setup

### Create a property

```graphql
mutation CreateProperty {
  createProperty(
    input: {
      name: "Sunningdale Apartments"
      address: "Plot 123, Sunningdale Road"
      city: "Lusaka"
      country: "Zambia"
    }
  ) {
    property {
      id
      name
      city
      occupancyRate
    }
  }
}
```

### Add a unit

```graphql
mutation AddUnit {
  createUnit(
    propertyId: "property-uuid"
    input: {
      unitNumber: "A1"
      unitType: "FLAT"
      baseRentAmount: 3500.00
    }
  ) {
    unit {
      id
      unitNumber
      unitType
      status
      baseRentAmount
    }
  }
}
```

### View properties with units

```graphql
query Properties {
  properties {
    id
    name
    city
    totalUnits
    vacantUnits
    occupancyRate
    units {
      id
      unitNumber
      unitType
      status
      baseRentAmount
    }
  }
}
```

---

## Tenant Onboarding

### Create a tenant

```graphql
mutation CreateTenant {
  createTenant(
    input: {
      fullName: "Mary Mwansa"
      phoneNumber: "+260966789012"
      nationalId: "123456/78/9"
      email: "mary.mwansa@example.com"
      emergencyContactName: "Peter Mwansa"
      emergencyContactPhone: "+260977654321"
    }
  ) {
    tenant {
      id
      fullName
      phoneNumber
      isActive
      outstandingBalance
    }
  }
}
```

### List tenants

```graphql
query ActiveTenants {
  tenants(active: true) {
    id
    fullName
    phoneNumber
    activeLeaseId
    outstandingBalance
  }
}
```

---

## Lease Creation

### Create a lease

```graphql
mutation CreateLease {
  createLease(
    input: {
      unitId: "unit-uuid"
      tenantId: "tenant-uuid"
      rentAmount: 3500.00
      startDate: "2026-05-01"
      endDate: "2027-04-30"
      paymentDay: 5
      depositAmount: 7000.00
    }
  ) {
    lease {
      id
      tenantName
      unitNumber
      propertyName
      rentAmount
      startDate
      endDate
      status
      paymentDay
      depositAmount
    }
  }
}
```

What happens automatically:
- The unit must be vacant
- The tenant must be active
- The tenant cannot already have an active lease
- The unit is marked occupied
- Twelve monthly rent schedules are generated

### View rent schedules

```graphql
query RentSchedules {
  rentSchedules(month: 5, year: 2026) {
    id
    tenantName
    unitNumber
    propertyName
    dueDate
    amountDue
    amountPaid
    status
    outstandingBalance
    periodMonth
    periodYear
  }
}
```

---

## Payment Recording

### Record a payment

```graphql
mutation RecordPayment {
  recordPayment(
    input: {
      rentScheduleId: "schedule-uuid"
      amount: 3500.00
      paymentDate: "2026-05-03"
      paymentMethod: "MTN_MOMO"
      transactionReference: "TXN987654"
      notes: "Received via MTN MoMo"
    }
  ) {
    result {
      message
      payment {
        id
        amount
        paymentDate
        paymentMethod
        transactionReference
      }
      receipt {
        paymentId
        tenantName
        unit
        property
        amount
        paymentMethod
        transactionReference
        paymentDate
        period
      }
    }
  }
}
```

What happens automatically:
- A payment record is created
- The rent schedule is updated
- Fully paid schedules move to `PAID`
- Payment confirmation notifications are triggered when appropriate

### View one schedule and its payment history

```graphql
query RentSchedule {
  rentSchedule(id: "schedule-uuid") {
    id
    status
    amountDue
    amountPaid
    outstandingBalance
    payments {
      id
      amount
      paymentDate
      paymentMethod
      transactionReference
    }
  }
}
```

### View tenant payment history

```graphql
query TenantPaymentHistory {
  tenantPaymentHistory(tenantId: "tenant-uuid") {
    id
    amount
    paymentDate
    paymentMethod
    transactionReference
  }
}
```

---

## Notifications

### View notification log

```graphql
query Notifications {
  notifications(status: "SENT") {
    id
    tenantName
    notificationType
    notificationTypeDisplay
    channel
    status
    statusDisplay
    sentAt
    message
  }
}
```

Background jobs still handle:
- marking overdue schedules as late
- sending rent due reminders
- sending late payment reminders

---

## Lease Termination

### Terminate a lease

```graphql
mutation TerminateLease {
  terminateLease(id: "lease-uuid") {
    lease {
      id
      status
      unitNumber
      tenantName
    }
  }
}
```

This preserves payment history and makes the unit vacant again.

---

## Dashboard Monitoring

### View landlord dashboard

```graphql
query Dashboard {
  dashboard {
    totalUnits
    occupiedUnits
    vacantUnits
    activeLeases
    paidThisMonth
    pendingThisMonth
    lateThisMonth
    totalExpectedThisMonth
    totalCollectedThisMonth
    outstandingSchedules {
      id
      tenantName
      unitNumber
      propertyName
      dueDate
      status
      outstandingBalance
    }
  }
}
```

---

## Best Practices

- Record payments as soon as mobile money confirmation arrives
- Keep tenant phone numbers in international format
- Use transaction references when available
- Watch the dashboard for late and pending balances
- Keep Celery and Redis running if you want reminder delivery

---

## Common Issues

### Authentication required
Make sure you are sending a Bearer token with the GraphQL request.

### Unit already occupied
Terminate the existing lease or choose a vacant unit first.

### Rent schedule already paid
Check the schedule's existing `payments` list before recording another payment.

### Notifications not sending
Verify notification provider settings in `.env` and confirm Celery workers are running.

---

**Last Updated**: April 2026
**Version**: 1.0.0
