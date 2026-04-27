# RentFlow - System Design And Architecture

## Overview

RentFlow is a Django application with a GraphQL API for landlords managing properties, tenants, leases, rent schedules, payments, and notifications.

The active API entrypoint is:

- `POST /graphql/`

The application also includes server-rendered landlord pages under `/app/`, background jobs via Celery, and notification delivery via provider adapters.

---

## Core Architecture

### Delivery Layer
- Django templates and web views for the landlord dashboard
- A GraphQL schema for API access
- JWT-based authentication for API clients

### Application Layer
- Service classes coordinate business workflows
- GraphQL mutations delegate to services instead of duplicating business logic
- Queries apply landlord scoping before returning data

### Domain Layer
- `Landlord` is the root scope for business data
- Domain rules live in models and services
- Domain exceptions capture business rule failures

### Infrastructure Layer
- PostgreSQL stores transactional data
- Redis backs Celery broker usage
- Celery workers and beat handle reminders and overdue processing
- Notification providers abstract WhatsApp and SMS delivery

---

## Main Bounded Contexts

### Users
- Landlord profile data
- JWT authentication flow
- Per-landlord data isolation

### Properties
- Properties owned by a landlord
- Units within a property
- Occupancy calculations and vacancy tracking

### Tenants
- Tenant records and contact details
- Lease lifecycle management
- Tenant payment history lookup

### Payments
- Rent schedules generated from leases
- Immutable payment records
- Dashboard summaries and outstanding balances

### Notifications
- Reminder and confirmation records
- Delivery status tracking
- Provider strategy abstraction

---

## GraphQL Shape

### Queries
- `me`
- `properties`
- `property(id)`
- `unit(id)`
- `tenants(active)`
- `tenant(id)`
- `tenantPaymentHistory(tenantId)`
- `leases(status)`
- `lease(id)`
- `rentSchedules(month, year, status)`
- `rentSchedule(id)`
- `dashboard`
- `notifications(status, type)`

### Mutations
- `registerLandlord`
- `obtainTokenPair`
- `refreshToken`
- `updateLandlordProfile`
- `createProperty`
- `updateProperty`
- `deleteProperty`
- `createUnit`
- `updateUnit`
- `deleteUnit`
- `createTenant`
- `updateTenant`
- `deactivateTenant`
- `createLease`
- `terminateLease`
- `recordPayment`
- `waiveRentSchedule`

---

## Key Workflow Design

### Lease creation
- Validate the tenant belongs to the authenticated landlord
- Validate the unit belongs to the authenticated landlord
- Ensure the unit is vacant
- Ensure the tenant is active and has no active lease
- Create the lease
- Mark the unit occupied
- Generate 12 rent schedules

### Payment recording
- Lock and fetch the target rent schedule
- Create an immutable payment record
- Update paid amount and schedule status
- Trigger payment confirmation when the schedule becomes fully paid

### Lease termination
- Mark the lease terminated
- Mark the unit vacant
- Preserve payment and schedule history for audit purposes

---

## Security Model

### Authentication
- JWT access and refresh tokens are issued through GraphQL mutations
- The GraphQL view accepts Bearer tokens and attaches the authenticated Django user

### Authorization
- Every query and mutation scopes access through the authenticated landlord
- Services enforce ownership checks before updates or deletes
- Cross-landlord access is treated as not found or unauthorized business access

### Data Isolation Pattern

```python
# Wrong
Property.objects.get(id=property_id)

# Correct
Property.objects.get(id=property_id, landlord=landlord)
```

---

## Background Processing

Celery handles recurring and asynchronous work:

- mark overdue schedules as `LATE`
- send rent due reminders
- send late payment reminders
- record notification delivery state

---

## Why This Shape

- GraphQL gives clients one endpoint with flexible field selection
- The service layer keeps business rules centralized
- Domain scoping through landlord keeps the tenancy model safe
- Background workers keep reminders and notifications out of the request path

---

**Version**: 1.0.0
**Last Updated**: April 2026
