# RentFlow — System Design & Architecture

## 🎯 Project Overview

RentFlow is a production-ready Django REST API designed for African landlords to manage rental properties where rent is paid via mobile money (MTN MoMo, Airtel Money, Zamtel). The system handles property management, tenant tracking, lease agreements, payment recording, and automated WhatsApp/SMS notifications.

---

## 🏗️ Architecture Principles

### Domain-Driven Design (DDD)
- **Aggregates**: Landlord is the root aggregate — all data is scoped through landlord
- **Bounded Contexts**: Clear separation between Properties, Tenants, Payments, and Notifications
- **Service Layer**: Business logic isolated in service classes, not in views or models
- **Domain Exceptions**: Custom exceptions for business rule violations

### Clean Architecture
```
┌─────────────────────────────────────────┐
│         API Layer (Views)               │
│  - REST endpoints                       │
│  - Request validation                   │
│  - Response serialization               │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│      Service Layer (Business Logic)     │
│  - PropertyService                      │
│  - TenantService / LeaseService         │
│  - PaymentService                       │
│  - NotificationService                  │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│       Domain Layer (Models)             │
│  - Landlord, Property, Unit             │
│  - Tenant, Lease                        │
│  - RentSchedule, Payment                │
│  - Notification                         │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│      Infrastructure Layer               │
│  - PostgreSQL database                  │
│  - Redis (Celery broker)                │
│  - WhatsApp/SMS providers               │
└─────────────────────────────────────────┘
```

---

## 📊 Database Schema & Relationships

### Entity Relationship Diagram

```
┌─────────────────┐
│   Django User   │
│  (auth_user)    │
└────────┬────────┘
         │ 1:1
         │
┌────────▼────────┐
│    Landlord     │◄──────────────────────────────┐
│  (users_landlord)│                              │
│  - business_name│                              │
│  - phone_number │                              │
│  - country      │                              │
│  - currency     │                              │
└────────┬────────┘                              │
         │ 1:N                                   │
         │                                       │
┌────────▼────────┐                              │
│    Property     │                              │
│(properties_prop)│                              │
│  - name         │                              │
│  - address      │                              │
│  - city         │                              │
└────────┬────────┘                              │
         │ 1:N                                   │
         │                                       │
┌────────▼────────┐         ┌──────────────┐    │
│      Unit       │         │    Tenant    │    │
│(properties_unit)│         │(tenants_ten) │    │
│  - unit_number  │         │  - full_name │    │
│  - unit_type    │         │  - phone     │    │
│  - status       │         │  - national_id│   │
│  - base_rent    │         │  - is_active │    │
└────────┬────────┘         └──────┬───────┘    │
         │                         │             │
         │ 1:N                     │ N:1         │
         │                         │             │
         │      ┌──────────────────▼─────┐       │
         └──────►      Lease             │       │
                │  (tenants_lease)       │       │
                │  - rent_amount         │       │
                │  - start_date          │       │
                │  - end_date            │       │
                │  - status              │       │
                │  - payment_day         │       │
                │  - deposit_amount      │       │
                └──────────┬─────────────┘       │
                           │ 1:N                 │
                           │                     │
                ┌──────────▼─────────────┐       │
                │    RentSchedule        │       │
                │(payments_rentschedule) │       │
                │  - due_date            │       │
                │  - amount_due          │       │
                │  - amount_paid         │       │
                │  - status              │       │
                │  - period_month        │       │
                │  - period_year         │       │
                └──────────┬─────────────┘       │
                           │ 1:N                 │
                           │                     │
                ┌──────────▼─────────────┐       │
                │      Payment           │       │
                │  (payments_payment)    │       │
                │  - amount              │       │
                │  - payment_date        │       │
                │  - payment_method      │       │
                │  - transaction_ref     │       │
                │  - recorded_by (User)  │       │
                └────────────────────────┘       │
                                                 │
                ┌────────────────────────────────┘
                │
                │
        ┌───────▼──────────┐
        │   Notification   │
        │(notifications_n) │
        │  - tenant        │
        │  - rent_schedule │
        │  - type          │
        │  - channel       │
        │  - message       │
        │  - status        │
        │  - sent_at       │
        └──────────────────┘
```

### Table Relationships

| Parent Table | Child Table | Relationship | Cascade Behavior |
|-------------|-------------|--------------|------------------|
| auth_user | users_landlord | 1:1 | CASCADE |
| users_landlord | properties_property | 1:N | CASCADE |
| users_landlord | tenants_tenant | 1:N | CASCADE |
| properties_property | properties_unit | 1:N | CASCADE |
| properties_unit | tenants_lease | 1:N | PROTECT |
| tenants_tenant | tenants_lease | 1:N | PROTECT |
| tenants_lease | payments_rentschedule | 1:N | PROTECT |
| payments_rentschedule | payments_payment | 1:N | PROTECT |
| tenants_tenant | notifications_notification | 1:N | CASCADE |
| payments_rentschedule | notifications_notification | 1:N | SET_NULL |

### Key Constraints

1. **Unique Together**:
   - `(property, unit_number)` — No duplicate unit numbers in same property
   - `(lease, period_month, period_year)` — One schedule per lease per month

2. **Business Rules Enforced**:
   - Only one ACTIVE lease per unit at a time
   - Only one ACTIVE lease per tenant at a time
   - Unit must be VACANT before creating a new lease
   - Tenant must be `is_active=True` to create a lease

---

## 🔄 Data Flow & Workflows

### 1. Landlord Onboarding
```
User Registration → Create Django User → Create Landlord Profile → JWT Token
```

### 2. Property Setup
```
Create Property → Add Units → Set base_rent_amount for each unit
```

### 3. Tenant Onboarding & Lease Creation
```
Create Tenant
    ↓
Create Lease (LeaseService.create_lease)
    ↓
├─ Validate: Unit is VACANT
├─ Validate: Tenant is ACTIVE
├─ Validate: Tenant has no other ACTIVE lease
    ↓
├─ Create Lease record (status=ACTIVE)
├─ Mark Unit as OCCUPIED
├─ Generate 12 RentSchedule entries (one per month)
    ↓
Return Lease
```

### 4. Payment Recording
```
Landlord receives mobile money payment
    ↓
POST /api/v1/rent-schedules/record-payment/
    ↓
PaymentService.record_payment()
    ↓
├─ Create Payment record (immutable audit trail)
├─ Update RentSchedule.amount_paid
├─ Update RentSchedule.status (PAID / PARTIALLY_PAID)
    ↓
If PAID → Trigger NotificationService
    ↓
├─ Create Notification record
├─ Send via WhatsApp/SMS provider
├─ Update Notification.status (SENT / FAILED)
    ↓
Return Payment
```

### 5. Automated Reminders (Celery Tasks)
```
Daily Celery Beat Task
    ↓
Mark Overdue Schedules
    ↓
├─ Find RentSchedule where due_date < today AND status=PENDING
├─ Update status to LATE
    ↓
Send Reminders
    ↓
├─ Find schedules due in 3 days → Send REMINDER_DUE
├─ Find schedules with status=LATE → Send REMINDER_LATE
```

### 6. Lease Termination
```
POST /api/v1/leases/{id}/terminate/
    ↓
LeaseService.terminate_lease()
    ↓
├─ Update Lease.status = TERMINATED
├─ Mark Unit.status = VACANT
    ↓
Return Lease
```

---

## 🔐 Security & Authorization

### Authentication
- **JWT (JSON Web Tokens)** via `djangorestframework-simplejwt`
- Token obtained via `POST /api/v1/auth/token/`
- Access token expires in 60 minutes (configurable)
- Refresh token expires in 7 days

### Authorization
- **IsLandlord** permission class on all endpoints
- All queries filtered by `landlord` — data isolation enforced at service layer
- No landlord can access another landlord's data

### Data Scoping Pattern
```python
# ❌ WRONG — No landlord filter
Property.objects.get(id=property_id)

# ✅ CORRECT — Always scope by landlord
Property.objects.get(id=property_id, landlord=landlord)
```

---

## 📡 API Design Patterns

### RESTful Conventions
- `GET /api/v1/properties/` — List all properties for landlord
- `POST /api/v1/properties/` — Create new property
- `GET /api/v1/properties/{id}/` — Retrieve single property
- `PATCH /api/v1/properties/{id}/` — Update property
- `DELETE /api/v1/properties/{id}/` — Delete property

### Custom Actions
- `POST /api/v1/tenants/{id}/deactivate/` — Deactivate tenant
- `POST /api/v1/leases/{id}/terminate/` — Terminate lease
- `POST /api/v1/rent-schedules/record-payment/` — Record payment
- `POST /api/v1/rent-schedules/{id}/waive/` — Waive rent schedule

### Filtering & Querying
```
GET /api/v1/rent-schedules/?month=3&year=2026&status=LATE
GET /api/v1/notifications/?status=FAILED
GET /api/v1/tenants/{id}/payment-history/
```

---

## 🔔 Notification System

### Provider Pattern (Strategy Pattern)
```python
AbstractNotificationProvider (Interface)
    ├─ StubWhatsAppProvider (Development)
    ├─ WhatsAppBusinessCloudProvider (Production)
    └─ AfricasTalkingSMSProvider (SMS fallback)
```

### Provider Swapping
Change `NOTIFICATION_PROVIDER` in `.env`:
- `stub` → Logs to console (safe for dev)
- `whatsapp` → Meta WhatsApp Business Cloud API
- `sms` → Africa's Talking SMS

### Notification Types
1. **REMINDER_DUE** — Sent 3 days before due date
2. **REMINDER_LATE** — Sent daily for overdue payments
3. **PAYMENT_CONFIRMED** — Sent immediately after payment recorded

---

## ⚙️ Background Tasks (Celery)

### Celery Workers
- Process async tasks (notifications, bulk operations)
- Configured with Redis as message broker

### Celery Beat (Scheduler)
- **Daily Task**: Mark overdue rent schedules as LATE
- **Daily Task**: Send rent due reminders (3 days before)
- **Daily Task**: Send late payment reminders

### Task Configuration
```python
# config/celery.py
app.conf.beat_schedule = {
    'mark-overdue-schedules': {
        'task': 'apps.payments.tasks.mark_overdue_schedules',
        'schedule': crontab(hour=1, minute=0),  # 1 AM daily
    },
    'send-rent-reminders': {
        'task': 'apps.notifications.tasks.send_rent_reminders',
        'schedule': crontab(hour=9, minute=0),  # 9 AM daily
    },
}
```

---

## 🧪 Testing Strategy

### Test Coverage
- **Unit Tests**: Service layer business logic
- **Integration Tests**: API endpoints with database
- **Factory Pattern**: `factory-boy` for test data generation

### Running Tests
```bash
pytest                                    # All tests
pytest apps/payments/tests/ -v           # Specific app
pytest --cov=apps --cov-report=html      # With coverage
```

---

## 📦 Deployment Architecture

### Docker Compose Stack
```
┌─────────────────────────────────────────┐
│  web (Django + Gunicorn)                │
│  Port: 8000                             │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  db (PostgreSQL 15)                     │
│  Port: 5432                             │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  redis (Redis 7)                        │
│  Port: 6379                             │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  celery_worker (Task processor)         │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  celery_beat (Scheduler)                │
└─────────────────────────────────────────┘
```

---

## 🔧 Configuration Management

### Environment Variables (.env)
```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=False
DJANGO_ENV=production

# Database
DATABASE_URL=postgresql://user:pass@db:5432/rentflow

# Redis
REDIS_URL=redis://redis:6379/0

# Notifications
NOTIFICATION_PROVIDER=whatsapp
WHATSAPP_ACCESS_TOKEN=your-token
WHATSAPP_PHONE_NUMBER_ID=your-phone-id

# SMS (optional)
AT_API_KEY=your-africas-talking-key
AT_USERNAME=your-username
```

### Settings Structure
```
config/settings/
├── base.py          # Shared settings
├── development.py   # Local dev overrides
└── production.py    # Production overrides
```

---

## 📈 Scalability Considerations

### Horizontal Scaling
- **Stateless API**: Can run multiple web containers behind load balancer
- **Celery Workers**: Can scale independently based on task queue depth
- **Database**: PostgreSQL with read replicas for reporting queries

### Performance Optimizations
- **select_related()**: Reduce N+1 queries on foreign keys
- **prefetch_related()**: Optimize reverse foreign key lookups
- **Database Indexing**: On frequently queried fields (landlord_id, status, due_date)
- **Redis Caching**: Cache dashboard summaries and frequently accessed data

### Monitoring & Observability
- **Sentry**: Error tracking and performance monitoring
- **Django Debug Toolbar**: Development query analysis
- **Celery Flower**: Task monitoring dashboard
- **PostgreSQL pg_stat_statements**: Query performance analysis

---

## 🚀 Future Enhancements

1. **Payment Gateway Integration**: Direct MTN MoMo / Airtel Money API integration
2. **Tenant Portal**: Self-service portal for tenants to view balances and pay online
3. **Reporting Dashboard**: Analytics on occupancy rates, payment trends, revenue
4. **Multi-Currency Support**: Handle multiple currencies per landlord
5. **Document Management**: Store lease agreements, receipts, ID copies
6. **Maintenance Requests**: Tenant-initiated maintenance ticket system
7. **Expense Tracking**: Record property maintenance and operational expenses
8. **Multi-Language Support**: Localization for different African countries

---

**Last Updated**: April 2026  
**Version**: 1.0.0
