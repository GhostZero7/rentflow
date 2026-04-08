# RentFlow — Requirements Specification

## 📋 Functional Requirements

### FR-1: User Management

#### FR-1.1: Landlord Registration
- System shall allow landlords to register with email and password
- System shall create a Landlord profile linked to Django User
- System shall collect: business_name, phone_number, country, currency
- System shall issue JWT tokens upon successful authentication

#### FR-1.2: Authentication
- System shall use JWT for stateless authentication
- Access tokens shall expire after 60 minutes
- Refresh tokens shall expire after 7 days
- System shall provide token refresh endpoint

#### FR-1.3: Profile Management
- Landlords shall be able to view and update their profile
- Landlords shall be able to change password
- System shall validate phone number format

---

### FR-2: Property Management

#### FR-2.1: Property CRUD
- Landlords shall be able to create properties with: name, address, city, country
- Landlords shall be able to list all their properties
- Landlords shall be able to update property details
- Landlords shall be able to delete properties (if no active leases)
- System shall calculate occupancy rate per property

#### FR-2.2: Unit Management
- Landlords shall be able to add units to properties
- Each unit shall have: unit_number, unit_type, status, base_rent_amount
- Unit types: ROOM, FLAT, HOUSE, COMMERCIAL
- Unit statuses: VACANT, OCCUPIED
- System shall enforce unique unit_number per property
- Landlords shall be able to update unit details
- Landlords shall be able to delete units (if no active leases)

---

### FR-3: Tenant Management

#### FR-3.1: Tenant CRUD
- Landlords shall be able to create tenants with: full_name, phone_number, national_id, email
- System shall collect emergency contact information
- Landlords shall be able to list all their tenants
- Landlords shall be able to update tenant details
- Landlords shall be able to deactivate tenants (soft delete)
- System shall prevent creating leases for inactive tenants

#### FR-3.2: Tenant Information
- System shall display tenant's active lease
- System shall display tenant's outstanding balance
- System shall display tenant's payment history
- System shall display tenant's notification history

---

### FR-4: Lease Management

#### FR-4.1: Lease Creation
- Landlords shall be able to create leases with:
  - unit_id, tenant_id, rent_amount, start_date, end_date (optional)
  - payment_day (1-31), deposit_amount
- System shall validate:
  - Unit must be VACANT
  - Tenant must be ACTIVE
  - Tenant cannot have multiple ACTIVE leases
- System shall automatically:
  - Mark unit as OCCUPIED
  - Generate 12 months of RentSchedule entries
  - Set lease status to ACTIVE

#### FR-4.2: Lease Termination
- Landlords shall be able to terminate active leases
- System shall automatically:
  - Update lease status to TERMINATED
  - Mark unit as VACANT
- System shall preserve all payment history

#### FR-4.3: Lease Information
- System shall display lease details with tenant and unit information
- System shall display all rent schedules for a lease
- System shall display payment history for a lease

---

### FR-5: Payment Management

#### FR-5.1: Rent Schedule Generation
- System shall automatically generate monthly rent schedules when lease is created
- Each schedule shall have: due_date, amount_due, period_month, period_year
- System shall prevent duplicate schedules for same lease/month/year
- Schedules shall be idempotent (safe to regenerate)

#### FR-5.2: Payment Recording
- Landlords shall be able to record payments with:
  - rent_schedule_id, amount, payment_date, payment_method, transaction_reference
- Payment methods: MTN_MOMO, AIRTEL_MONEY, ZAMTEL, CASH, OTHER
- System shall:
  - Create immutable Payment record
  - Update RentSchedule.amount_paid
  - Update RentSchedule.status (PAID, PARTIALLY_PAID)
  - Trigger payment confirmation notification if fully paid
- System shall prevent overpayment (cap at amount_due)

#### FR-5.3: Payment Queries
- Landlords shall be able to list rent schedules filtered by:
  - month, year, status, tenant
- Landlords shall be able to view payment history per tenant
- System shall calculate outstanding balance per tenant
- System shall display payment receipt data

#### FR-5.4: Schedule Status Management
- System shall automatically mark PENDING schedules as LATE when due_date passes
- Landlords shall be able to manually waive rent schedules
- Schedule statuses: PENDING, PAID, LATE, PARTIALLY_PAID, WAIVED

---

### FR-6: Notification System

#### FR-6.1: Notification Types
- System shall send REMINDER_DUE notifications 3 days before due date
- System shall send REMINDER_LATE notifications for overdue payments
- System shall send PAYMENT_CONFIRMED notifications immediately after payment

#### FR-6.2: Notification Channels
- System shall support WhatsApp notifications (primary)
- System shall support SMS notifications (fallback)
- System shall allow provider switching via configuration

#### FR-6.3: Notification Tracking
- System shall create Notification record for each message
- System shall track: tenant, rent_schedule, type, channel, message, status
- Statuses: PENDING, SENT, FAILED
- System shall record failure_reason for failed notifications
- System shall record sent_at timestamp for successful notifications

#### FR-6.4: Notification Management
- Landlords shall be able to view notification log
- Landlords shall be able to filter notifications by status
- System shall retry failed notifications (future enhancement)

---

### FR-7: Dashboard & Reporting

#### FR-7.1: Dashboard Summary
- System shall display for current month:
  - Total units, occupied units, vacant units
  - Active leases count
  - Paid schedules count
  - Pending schedules count
  - Late schedules count
  - Total expected rent
  - Total collected rent

#### FR-7.2: Property Analytics
- System shall calculate occupancy rate per property
- System shall list vacant units per property

---

### FR-8: Background Tasks

#### FR-8.1: Scheduled Tasks
- System shall run daily task to mark overdue schedules as LATE (1 AM)
- System shall run daily task to send rent due reminders (9 AM)
- System shall run daily task to send late payment reminders (9 AM)

#### FR-8.2: Async Processing
- System shall process notifications asynchronously via Celery
- System shall use Redis as message broker
- System shall log task execution results

---

## 🔒 Non-Functional Requirements

### NFR-1: Security

#### NFR-1.1: Authentication & Authorization
- All API endpoints shall require JWT authentication
- System shall enforce landlord-scoped data access
- System shall prevent cross-landlord data access
- System shall use HTTPS in production
- System shall hash passwords using Django's PBKDF2 algorithm

#### NFR-1.2: Data Protection
- System shall validate all user inputs
- System shall sanitize data before database insertion
- System shall use parameterized queries to prevent SQL injection
- System shall implement CORS restrictions

#### NFR-1.3: Audit Trail
- System shall record created_at and updated_at for all entities
- Payment records shall be immutable (no updates or deletes)
- System shall track who recorded each payment (recorded_by)

---

### NFR-2: Performance

#### NFR-2.1: Response Times
- API endpoints shall respond within 200ms for simple queries
- API endpoints shall respond within 500ms for complex queries
- Dashboard summary shall respond within 1 second

#### NFR-2.2: Database Optimization
- System shall use select_related() for foreign key queries
- System shall use prefetch_related() for reverse foreign key queries
- System shall index frequently queried fields

#### NFR-2.3: Scalability
- System shall support 1000+ concurrent users
- System shall handle 10,000+ properties per landlord
- System shall handle 100,000+ payment records

---

### NFR-3: Reliability

#### NFR-3.1: Data Integrity
- System shall use database transactions for multi-step operations
- System shall use PROTECT on foreign keys to prevent accidental deletions
- System shall enforce unique constraints at database level

#### NFR-3.2: Error Handling
- System shall return meaningful error messages
- System shall log all exceptions with stack traces
- System shall use Sentry for error tracking in production
- Notification failures shall not rollback payment transactions

#### NFR-3.3: Availability
- System shall have 99.5% uptime
- System shall implement health check endpoints
- System shall use database connection pooling

---

### NFR-4: Maintainability

#### NFR-4.1: Code Quality
- System shall follow PEP 8 style guide
- System shall maintain 80%+ test coverage
- System shall use type hints where applicable
- System shall document all service methods

#### NFR-4.2: Architecture
- System shall separate business logic into service layer
- System shall use dependency injection for providers
- System shall follow SOLID principles
- System shall use abstract base classes for extensibility

#### NFR-4.3: Configuration
- System shall use environment variables for configuration
- System shall support multiple environments (dev, staging, prod)
- System shall externalize secrets (no hardcoded credentials)

---

### NFR-5: Usability

#### NFR-5.1: API Design
- API shall follow RESTful conventions
- API shall return consistent JSON responses
- API shall use HTTP status codes correctly
- API shall provide OpenAPI/Swagger documentation

#### NFR-5.2: Error Messages
- Error messages shall be clear and actionable
- Error messages shall not expose sensitive information
- Error messages shall include error codes for debugging

---

### NFR-6: Compatibility

#### NFR-6.1: Platform Support
- System shall run on Linux, macOS, Windows
- System shall support Python 3.11+
- System shall support PostgreSQL 13+
- System shall support Redis 6+

#### NFR-6.2: Browser Support
- API documentation shall work on modern browsers (Chrome, Firefox, Safari, Edge)

---

### NFR-7: Deployment

#### NFR-7.1: Containerization
- System shall provide Docker configuration
- System shall provide docker-compose for local development
- System shall use multi-stage Docker builds for production

#### NFR-7.2: Environment Management
- System shall support environment-specific settings
- System shall use .env files for local configuration
- System shall support 12-factor app principles

---

### NFR-8: Monitoring & Observability

#### NFR-8.1: Logging
- System shall log all API requests
- System shall log all payment transactions
- System shall log all notification attempts
- System shall use structured logging (JSON format)

#### NFR-8.2: Metrics
- System shall expose Celery task metrics
- System shall track API response times
- System shall track database query performance

---

## 🎯 Business Rules

### BR-1: Lease Rules
1. Only one ACTIVE lease per unit at any time
2. Only one ACTIVE lease per tenant at any time
3. Unit must be VACANT before creating new lease
4. Tenant must be ACTIVE to create lease
5. Lease termination automatically frees the unit

### BR-2: Payment Rules
1. Payments cannot exceed amount_due (no overpayment)
2. Payment records are immutable (audit trail)
3. Partial payments update status to PARTIALLY_PAID
4. Full payment updates status to PAID
5. Payment confirmation sent only when fully paid

### BR-3: Schedule Rules
1. One RentSchedule per lease per month/year
2. Schedules generated automatically on lease creation
3. PENDING schedules become LATE after due_date
4. Waived schedules do not require payment

### BR-4: Data Scoping Rules
1. All data scoped by landlord (multi-tenancy)
2. Landlords cannot access other landlords' data
3. All queries must filter by landlord

### BR-5: Notification Rules
1. Notification failure does not rollback payment
2. Notifications sent asynchronously
3. Failed notifications logged for retry

---

## 🔄 User Stories

### Epic 1: Property Setup
- **US-1.1**: As a landlord, I want to add my properties so I can manage them
- **US-1.2**: As a landlord, I want to add units to properties so I can track rentals
- **US-1.3**: As a landlord, I want to see occupancy rates so I know which properties are performing well

### Epic 2: Tenant Management
- **US-2.1**: As a landlord, I want to register tenants so I can track who rents from me
- **US-2.2**: As a landlord, I want to see tenant payment history so I know who pays on time
- **US-2.3**: As a landlord, I want to deactivate tenants who move out

### Epic 3: Lease Management
- **US-3.1**: As a landlord, I want to create leases so tenants can occupy units
- **US-3.2**: As a landlord, I want to terminate leases when tenants move out
- **US-3.3**: As a landlord, I want rent schedules generated automatically so I don't have to create them manually

### Epic 4: Payment Tracking
- **US-4.1**: As a landlord, I want to record mobile money payments so I can track rent collection
- **US-4.2**: As a landlord, I want to see outstanding balances so I know who owes rent
- **US-4.3**: As a landlord, I want to filter payments by month so I can reconcile accounts

### Epic 5: Notifications
- **US-5.1**: As a landlord, I want tenants to receive rent reminders so they pay on time
- **US-5.2**: As a landlord, I want tenants to receive payment confirmations so they have proof
- **US-5.3**: As a landlord, I want to see notification delivery status so I know if messages were sent

### Epic 6: Dashboard
- **US-6.1**: As a landlord, I want to see a dashboard summary so I can monitor my business
- **US-6.2**: As a landlord, I want to see how much rent I collected this month
- **US-6.3**: As a landlord, I want to see how many payments are late

---

**Last Updated**: April 2026  
**Version**: 1.0.0
