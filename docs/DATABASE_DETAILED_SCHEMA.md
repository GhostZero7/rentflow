# RentFlow - Detailed Database Schema & Table Interactions

## 📊 **Database Overview**

RentFlow uses a **PostgreSQL database** with a **multi-tenant architecture** where all data is scoped by `Landlord`. The schema follows **Domain-Driven Design** principles with clear bounded contexts and relationships.

**Key Design Principles:**
- **UUID Primary Keys** - All tables use UUID for security and scalability
- **Audit Trail** - All tables have `created_at` and `updated_at` timestamps
- **Data Scoping** - All business data is scoped through `Landlord` for multi-tenancy
- **Referential Integrity** - Foreign keys use `PROTECT` to prevent accidental deletions
- **Immutable Records** - Payment records are never updated/deleted for audit compliance

---

## 🏗️ **Core Table Structure**

### **Base Model Pattern**
All domain models inherit from `BaseModel` which provides:
```sql
id UUID PRIMARY KEY DEFAULT gen_random_uuid()
created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
```

---

## 👤 **User Management Context**

### **auth_user** (Django Built-in)
Standard Django user table for authentication.
```sql
CREATE TABLE auth_user (
    id SERIAL PRIMARY KEY,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254),
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    password VARCHAR(128) NOT NULL,
    is_staff BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    date_joined TIMESTAMP WITH TIME ZONE NOT NULL
);
```

### **users_landlord** (Root Aggregate)
**Purpose:** Central entity that scopes all business data. Every landlord gets their own isolated data space.

```sql
CREATE TABLE users_landlord (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id INTEGER UNIQUE NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    business_name VARCHAR(200),
    phone_number VARCHAR(20) NOT NULL,
    country VARCHAR(100) DEFAULT 'Zambia',
    currency VARCHAR(10) DEFAULT 'ZMW',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);
```

**Relationships:**
- **1:1 with auth_user** - Each Django user can have one landlord profile
- **1:Many with properties** - A landlord owns multiple properties
- **1:Many with tenants** - A landlord manages multiple tenants

**Business Rules:**
- Acts as the root aggregate for all business data
- All queries must filter by landlord for data isolation
- Deletion cascades to all related business data

---

## 🏢 **Property Management Context**

### **properties_property**
**Purpose:** Represents a physical building or location containing rental units.

```sql
CREATE TABLE properties_property (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    landlord_id UUID NOT NULL REFERENCES users_landlord(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) DEFAULT 'Zambia',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_properties_property_landlord ON properties_property(landlord_id);
```

### **properties_unit**
**Purpose:** Individual rentable spaces within a property (rooms, flats, houses).

```sql
CREATE TABLE properties_unit (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    property_id UUID NOT NULL REFERENCES properties_property(id) ON DELETE CASCADE,
    unit_number VARCHAR(50) NOT NULL,
    unit_type VARCHAR(20) DEFAULT 'FLAT' CHECK (unit_type IN ('ROOM', 'FLAT', 'HOUSE', 'COMMERCIAL')),
    status VARCHAR(20) DEFAULT 'VACANT' CHECK (status IN ('VACANT', 'OCCUPIED')),
    base_rent_amount DECIMAL(12,2) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    
    UNIQUE(property_id, unit_number)
);

CREATE INDEX idx_properties_unit_property ON properties_unit(property_id);
CREATE INDEX idx_properties_unit_status ON properties_unit(status);
```

**Relationships:**
- **Many:1 with properties_property** - Multiple units belong to one property
- **1:Many with tenants_lease** - A unit can have multiple leases over time (but only one active)

**Business Rules:**
- `unit_number` must be unique within a property
- Only one `ACTIVE` lease per unit at any time
- Status automatically managed by lease creation/termination

---

## 👥 **Tenant Management Context**

### **tenants_tenant**
**Purpose:** People who rent units from the landlord.

```sql
CREATE TABLE tenants_tenant (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    landlord_id UUID NOT NULL REFERENCES users_landlord(id) ON DELETE CASCADE,
    full_name VARCHAR(200) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    normalized_phone_number VARCHAR(20) UNIQUE NOT NULL,
    national_id VARCHAR(50),
    email VARCHAR(254),
    emergency_contact_name VARCHAR(200),
    emergency_contact_phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    phone_verified_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_tenants_tenant_landlord ON tenants_tenant(landlord_id);
CREATE INDEX idx_tenants_tenant_phone ON tenants_tenant(normalized_phone_number);
CREATE INDEX idx_tenants_tenant_active ON tenants_tenant(is_active);
```

### **tenants_lease**
**Purpose:** Contractual relationship between a tenant and a unit for a specific period.

```sql
CREATE TABLE tenants_lease (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL REFERENCES properties_unit(id) ON DELETE PROTECT,
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id) ON DELETE PROTECT,
    rent_amount DECIMAL(12,2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'EXPIRED', 'TERMINATED')),
    payment_day INTEGER DEFAULT 1 CHECK (payment_day >= 1 AND payment_day <= 31),
    deposit_amount DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_tenants_lease_unit ON tenants_lease(unit_id);
CREATE INDEX idx_tenants_lease_tenant ON tenants_lease(tenant_id);
CREATE INDEX idx_tenants_lease_status ON tenants_lease(status);
```

### **tenants_logincode**
**Purpose:** One-time codes for tenant portal authentication.

```sql
CREATE TABLE tenants_logincode (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id) ON DELETE CASCADE,
    code_hash VARCHAR(128) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    delivery_channel VARCHAR(20) DEFAULT 'WHATSAPP' CHECK (delivery_channel IN ('WHATSAPP', 'SMS')),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_tenants_logincode_tenant ON tenants_logincode(tenant_id);
CREATE INDEX idx_tenants_logincode_expires ON tenants_logincode(expires_at);
```

### **tenants_complaint**
**Purpose:** Maintenance requests and complaints from tenants.

```sql
CREATE TABLE tenants_complaint (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id) ON DELETE CASCADE,
    lease_id UUID REFERENCES tenants_lease(id) ON DELETE SET NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    image VARCHAR(100), -- ImageField path
    status VARCHAR(20) DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED')),
    landlord_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_tenants_complaint_tenant ON tenants_complaint(tenant_id);
CREATE INDEX idx_tenants_complaint_status ON tenants_complaint(status);
```

**Relationships:**
- **Many:1 with users_landlord** - Tenants belong to one landlord
- **1:Many with tenants_lease** - A tenant can have multiple leases over time
- **1:Many with notifications** - Tenants receive multiple notifications
- **1:Many with payment_submissions** - Tenants submit payment confirmations

**Business Rules:**
- `normalized_phone_number` is globally unique for tenant portal login
- Only one `ACTIVE` lease per tenant at any time
- Soft deletion via `is_active` flag

---

## 💰 **Payment Management Context**

### **payments_rentschedule**
**Purpose:** What a tenant owes for a specific month. Generated automatically when lease is created.

```sql
CREATE TABLE payments_rentschedule (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lease_id UUID NOT NULL REFERENCES tenants_lease(id) ON DELETE PROTECT,
    due_date DATE NOT NULL,
    amount_due DECIMAL(12,2) NOT NULL,
    amount_paid DECIMAL(12,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'PAID', 'LATE', 'PARTIALLY_PAID', 'WAIVED')),
    period_month INTEGER NOT NULL CHECK (period_month >= 1 AND period_month <= 12),
    period_year INTEGER NOT NULL CHECK (period_year >= 2020),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    
    UNIQUE(lease_id, period_month, period_year)
);

CREATE INDEX idx_payments_rentschedule_lease ON payments_rentschedule(lease_id);
CREATE INDEX idx_payments_rentschedule_status ON payments_rentschedule(status);
CREATE INDEX idx_payments_rentschedule_due_date ON payments_rentschedule(due_date);
CREATE INDEX idx_payments_rentschedule_period ON payments_rentschedule(period_year, period_month);
```

### **payments_payment**
**Purpose:** Immutable record of money received. Never updated or deleted for audit trail.

```sql
CREATE TABLE payments_payment (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rent_schedule_id UUID NOT NULL REFERENCES payments_rentschedule(id) ON DELETE PROTECT,
    amount DECIMAL(12,2) NOT NULL,
    payment_date DATE NOT NULL,
    payment_method VARCHAR(20) DEFAULT 'MTN_MOMO' CHECK (payment_method IN ('MTN_MOMO', 'AIRTEL_MONEY', 'ZAMTEL', 'CASH', 'OTHER')),
    transaction_reference VARCHAR(100),
    notes TEXT,
    recorded_by_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE PROTECT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_payments_payment_schedule ON payments_payment(rent_schedule_id);
CREATE INDEX idx_payments_payment_date ON payments_payment(payment_date);
CREATE INDEX idx_payments_payment_method ON payments_payment(payment_method);
CREATE INDEX idx_payments_payment_recorded_by ON payments_payment(recorded_by_id);
```

### **payments_submission**
**Purpose:** Tenant-submitted payment confirmations awaiting landlord approval.

```sql
CREATE TABLE payments_submission (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id) ON DELETE CASCADE,
    lease_id UUID REFERENCES tenants_lease(id) ON DELETE SET NULL,
    suggested_rent_schedule_id UUID REFERENCES payments_rentschedule(id) ON DELETE SET NULL,
    payment_id UUID UNIQUE REFERENCES payments_payment(id) ON DELETE SET NULL,
    raw_message TEXT NOT NULL,
    parsed_provider VARCHAR(100) NOT NULL,
    parsed_amount DECIMAL(12,2) NOT NULL,
    parsed_sender_phone VARCHAR(20) NOT NULL,
    transaction_reference VARCHAR(100) NOT NULL,
    payment_method VARCHAR(20) DEFAULT 'OTHER',
    screenshot VARCHAR(100), -- ImageField path
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'CONFIRMED', 'REJECTED')),
    landlord_notes TEXT,
    confirmed_at TIMESTAMP WITH TIME ZONE,
    rejected_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_payments_submission_tenant ON payments_submission(tenant_id);
CREATE INDEX idx_payments_submission_status ON payments_submission(status);
CREATE INDEX idx_payments_submission_schedule ON payments_submission(suggested_rent_schedule_id);
```

**Relationships:**
- **Many:1 with tenants_lease** - Multiple schedules per lease (monthly)
- **1:Many with payments_payment** - Multiple payments can be made against one schedule
- **1:1 with payments_submission** - Each payment can have one submission that created it

**Business Rules:**
- One schedule per lease per month/year (enforced by unique constraint)
- Payments are immutable once created
- Payment amount cannot exceed `amount_due` (no overpayment)
- Status automatically calculated based on `amount_paid` vs `amount_due`

---

## 📱 **Notification Context**

### **notifications_notification**
**Purpose:** Record of all outbound communications to tenants (WhatsApp, SMS, Email).

```sql
CREATE TABLE notifications_notification (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id) ON DELETE CASCADE,
    rent_schedule_id UUID REFERENCES payments_rentschedule(id) ON DELETE SET NULL,
    notification_type VARCHAR(30) NOT NULL CHECK (notification_type IN ('REMINDER_DUE', 'REMINDER_LATE', 'PAYMENT_CONFIRMED')),
    channel VARCHAR(20) DEFAULT 'WHATSAPP' CHECK (channel IN ('WHATSAPP', 'SMS', 'EMAIL')),
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'SENT', 'FAILED')),
    provider_reference VARCHAR(255),
    failure_reason TEXT,
    sent_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_notifications_notification_tenant ON notifications_notification(tenant_id);
CREATE INDEX idx_notifications_notification_schedule ON notifications_notification(rent_schedule_id);
CREATE INDEX idx_notifications_notification_type ON notifications_notification(notification_type);
CREATE INDEX idx_notifications_notification_status ON notifications_notification(status);
CREATE INDEX idx_notifications_notification_sent_at ON notifications_notification(sent_at);
```

**Relationships:**
- **Many:1 with tenants_tenant** - Multiple notifications per tenant
- **Many:1 with payments_rentschedule** - Notifications can be linked to specific rent periods

**Business Rules:**
- Notifications are created immediately but sent asynchronously
- Delivery failure doesn't rollback business transactions
- Status tracking for delivery confirmation and retry logic

---

## 🔄 **Table Interaction Flows**

### **1. Landlord Registration Flow**
```
auth_user (Django user created)
    ↓
users_landlord (Profile created, linked to user)
```

### **2. Property Setup Flow**
```
users_landlord
    ↓
properties_property (Landlord creates property)
    ↓
properties_unit (Landlord adds units to property)
```

### **3. Tenant Onboarding Flow**
```
users_landlord
    ↓
tenants_tenant (Landlord creates tenant record)
    ↓
tenants_lease (Landlord creates lease linking tenant to unit)
    ↓
properties_unit.status = 'OCCUPIED' (Unit marked as occupied)
    ↓
payments_rentschedule (12 monthly schedules auto-generated)
```

### **4. Payment Recording Flow**
```
payments_rentschedule (Outstanding rent exists)
    ↓
payments_payment (Landlord records payment)
    ↓
payments_rentschedule.amount_paid += payment.amount (Schedule updated)
    ↓
payments_rentschedule.status = 'PAID'/'PARTIALLY_PAID' (Status calculated)
    ↓
notifications_notification (Payment confirmation sent to tenant)
```

### **5. Tenant Payment Submission Flow**
```
tenants_tenant (Tenant receives mobile money confirmation)
    ↓
payments_submission (Tenant submits payment via portal)
    ↓
[Landlord reviews in notifications section]
    ↓
payments_payment (Created when landlord approves)
    ↓
payments_submission.payment_id = payment.id (Linked)
    ↓
payments_rentschedule (Updated with payment)
```

### **6. Notification Flow**
```
[Business Event: Rent due, payment received, etc.]
    ↓
notifications_notification (Created with PENDING status)
    ↓
[Celery background task]
    ↓
[WhatsApp/SMS Provider API call]
    ↓
notifications_notification.status = 'SENT'/'FAILED' (Status updated)
```

### **7. Lease Termination Flow**
```
tenants_lease.status = 'TERMINATED' (Lease ended)
    ↓
properties_unit.status = 'VACANT' (Unit freed)
    ↓
[All payment history preserved for audit]
```

---

## 🔍 **Key Query Patterns**

### **Landlord Dashboard Queries**
```sql
-- Get dashboard summary for current month
SELECT 
    COUNT(DISTINCT u.id) as total_units,
    COUNT(DISTINCT CASE WHEN u.status = 'OCCUPIED' THEN u.id END) as occupied_units,
    COUNT(DISTINCT l.id) as active_leases,
    COUNT(DISTINCT CASE WHEN rs.status = 'PAID' THEN rs.id END) as paid_schedules,
    SUM(rs.amount_due) as total_expected,
    SUM(rs.amount_paid) as total_collected
FROM users_landlord ll
LEFT JOIN properties_property p ON p.landlord_id = ll.id
LEFT JOIN properties_unit u ON u.property_id = p.id
LEFT JOIN tenants_lease l ON l.unit_id = u.id AND l.status = 'ACTIVE'
LEFT JOIN payments_rentschedule rs ON rs.lease_id = l.id 
    AND rs.period_month = EXTRACT(MONTH FROM NOW())
    AND rs.period_year = EXTRACT(YEAR FROM NOW())
WHERE ll.id = $landlord_id;
```

### **Outstanding Balances Query**
```sql
-- Get all outstanding rent for a landlord
SELECT 
    t.full_name,
    u.unit_number,
    p.name as property_name,
    rs.period_month,
    rs.period_year,
    rs.amount_due,
    rs.amount_paid,
    (rs.amount_due - rs.amount_paid) as outstanding
FROM payments_rentschedule rs
JOIN tenants_lease l ON l.id = rs.lease_id
JOIN tenants_tenant t ON t.id = l.tenant_id
JOIN properties_unit u ON u.id = l.unit_id
JOIN properties_property p ON p.id = u.property_id
WHERE p.landlord_id = $landlord_id
    AND rs.status IN ('PENDING', 'LATE', 'PARTIALLY_PAID')
ORDER BY rs.due_date;
```

### **Payment History Query**
```sql
-- Get payment history for a tenant
SELECT 
    p.payment_date,
    p.amount,
    p.payment_method,
    p.transaction_reference,
    rs.period_month,
    rs.period_year
FROM payments_payment p
JOIN payments_rentschedule rs ON rs.id = p.rent_schedule_id
JOIN tenants_lease l ON l.id = rs.lease_id
WHERE l.tenant_id = $tenant_id
ORDER BY p.payment_date DESC;
```

---

## 🔒 **Data Security & Integrity**

### **Multi-Tenancy Enforcement**
Every query must include landlord scoping:
```sql
-- ❌ WRONG - Can access other landlords' data
SELECT * FROM tenants_tenant WHERE id = $tenant_id;

-- ✅ CORRECT - Properly scoped
SELECT * FROM tenants_tenant 
WHERE id = $tenant_id AND landlord_id = $current_landlord_id;
```

### **Referential Integrity**
- **CASCADE**: User deletion cascades to landlord and all business data
- **PROTECT**: Prevents deletion of referenced records (leases, payments)
- **SET NULL**: Soft references that can be orphaned (complaints, submissions)

### **Audit Trail**
- All tables have `created_at` and `updated_at` timestamps
- Payment records are immutable (never updated/deleted)
- User actions tracked via `recorded_by` foreign keys

### **Data Validation**
- Check constraints on enum fields (status, type, etc.)
- Unique constraints prevent duplicate schedules
- Foreign key constraints ensure referential integrity
- Positive amount constraints on financial fields

---

## 📈 **Performance Considerations**

### **Indexing Strategy**
- **Primary Keys**: UUID with B-tree indexes
- **Foreign Keys**: All foreign keys are indexed
- **Query Filters**: Status, date, and landlord_id fields indexed
- **Composite Indexes**: On frequently queried combinations

### **Query Optimization**
- Use `select_related()` for forward foreign keys
- Use `prefetch_related()` for reverse foreign keys and many-to-many
- Avoid N+1 queries with proper prefetching
- Use database aggregation for dashboard summaries

### **Scaling Considerations**
- UUID primary keys support horizontal partitioning
- Landlord-based sharding possible for large scale
- Read replicas for reporting queries
- Connection pooling for high concurrency

---

## 🎯 **Business Rules Enforced by Schema**

1. **One Active Lease Per Unit**: Enforced at application layer
2. **One Active Lease Per Tenant**: Enforced at application layer  
3. **Unique Rent Schedules**: `UNIQUE(lease_id, period_month, period_year)`
4. **Immutable Payments**: No UPDATE/DELETE permissions on payments table
5. **Data Scoping**: All queries filtered by landlord_id
6. **Referential Integrity**: PROTECT on critical relationships
7. **Audit Trail**: Automatic timestamps on all records

---

**Schema Version**: 1.0.0  
**Last Updated**: May 8, 2026  
**Database**: PostgreSQL 13+  
**Total Tables**: 11 (3 Django built-in + 8 business tables)