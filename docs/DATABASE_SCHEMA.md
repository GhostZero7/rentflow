# RentFlow — Database Schema Reference

## 📊 Complete Database Schema

This document provides detailed information about all database tables, columns, relationships, and constraints.

---

## Table of Contents

1. [Schema Overview](#schema-overview)
2. [Table Definitions](#table-definitions)
3. [Relationships](#relationships)
4. [Indexes](#indexes)
5. [Constraints](#constraints)
6. [Sample Queries](#sample-queries)

---

## Schema Overview

### Tables Summary

| Table | Purpose | Row Estimate |
|-------|---------|--------------|
| auth_user | Django authentication | 1 per landlord |
| users_landlord | Landlord profiles | 1 per landlord |
| properties_property | Physical properties | 10-100 per landlord |
| properties_unit | Rental units | 50-500 per landlord |
| tenants_tenant | Tenant information | 50-500 per landlord |
| tenants_lease | Lease agreements | 50-500 per landlord |
| payments_rentschedule | Monthly rent obligations | 600-6000 per landlord |
| payments_payment | Payment records | 600-6000 per landlord |
| notifications_notification | Notification log | 1000-10000 per landlord |

---

## Table Definitions

### 1. auth_user (Django Built-in)

**Purpose**: Django's default user authentication table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-increment ID |
| username | VARCHAR(150) | UNIQUE, NOT NULL | Login username |
| email | VARCHAR(254) | NOT NULL | Email address |
| password | VARCHAR(128) | NOT NULL | Hashed password |
| first_name | VARCHAR(150) | | First name |
| last_name | VARCHAR(150) | | Last name |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |
| is_staff | BOOLEAN | DEFAULT FALSE | Admin access |
| is_superuser | BOOLEAN | DEFAULT FALSE | Superuser access |
| date_joined | TIMESTAMP | NOT NULL | Registration date |
| last_login | TIMESTAMP | NULL | Last login timestamp |

---

### 2. users_landlord

**Purpose**: Extended landlord profile linked to Django user

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| user_id | INTEGER | FOREIGN KEY, UNIQUE | Link to auth_user |
| business_name | VARCHAR(200) | | Business/company name |
| phone_number | VARCHAR(20) | NOT NULL | Contact phone |
| country | VARCHAR(100) | DEFAULT 'Zambia' | Operating country |
| currency | VARCHAR(10) | DEFAULT 'ZMW' | Currency code |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `user_id` → `auth_user.id` ON DELETE CASCADE

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE on `user_id`

---

### 3. properties_property

**Purpose**: Physical properties containing rental units

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| landlord_id | UUID | FOREIGN KEY, NOT NULL | Owner landlord |
| name | VARCHAR(200) | NOT NULL | Property name |
| address | TEXT | NOT NULL | Full address |
| city | VARCHAR(100) | NOT NULL | City location |
| country | VARCHAR(100) | DEFAULT 'Zambia' | Country |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `landlord_id` → `users_landlord.id` ON DELETE CASCADE

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `landlord_id`
- INDEX on `name`

---

### 4. properties_unit

**Purpose**: Individual rental units within properties

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| property_id | UUID | FOREIGN KEY, NOT NULL | Parent property |
| unit_number | VARCHAR(50) | NOT NULL | Unit identifier |
| unit_type | VARCHAR(20) | NOT NULL | ROOM/FLAT/HOUSE/COMMERCIAL |
| status | VARCHAR(20) | NOT NULL | VACANT/OCCUPIED |
| base_rent_amount | DECIMAL(12,2) | NOT NULL | Monthly rent |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `property_id` → `properties_property.id` ON DELETE CASCADE

**Unique Constraints**:
- UNIQUE (`property_id`, `unit_number`)

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `property_id`
- INDEX on `status`
- UNIQUE INDEX on (`property_id`, `unit_number`)

**Check Constraints**:
- `unit_type` IN ('ROOM', 'FLAT', 'HOUSE', 'COMMERCIAL')
- `status` IN ('VACANT', 'OCCUPIED')
- `base_rent_amount` > 0

---

### 5. tenants_tenant

**Purpose**: Tenant information and contact details

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| landlord_id | UUID | FOREIGN KEY, NOT NULL | Landlord owner |
| full_name | VARCHAR(200) | NOT NULL | Tenant full name |
| phone_number | VARCHAR(20) | NOT NULL | Contact phone |
| national_id | VARCHAR(50) | | National ID number |
| email | VARCHAR(254) | NULL | Email address |
| emergency_contact_name | VARCHAR(200) | | Emergency contact |
| emergency_contact_phone | VARCHAR(20) | | Emergency phone |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `landlord_id` → `users_landlord.id` ON DELETE CASCADE

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `landlord_id`
- INDEX on `full_name`
- INDEX on `is_active`

---

### 6. tenants_lease

**Purpose**: Lease agreements between tenants and units

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| unit_id | UUID | FOREIGN KEY, NOT NULL | Rented unit |
| tenant_id | UUID | FOREIGN KEY, NOT NULL | Tenant |
| rent_amount | DECIMAL(12,2) | NOT NULL | Monthly rent |
| start_date | DATE | NOT NULL | Lease start |
| end_date | DATE | NULL | Lease end (optional) |
| status | VARCHAR(20) | NOT NULL | ACTIVE/EXPIRED/TERMINATED |
| payment_day | SMALLINT | DEFAULT 1 | Day of month (1-31) |
| deposit_amount | DECIMAL(12,2) | DEFAULT 0 | Security deposit |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `unit_id` → `properties_unit.id` ON DELETE PROTECT
- `tenant_id` → `tenants_tenant.id` ON DELETE PROTECT

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `unit_id`
- INDEX on `tenant_id`
- INDEX on `status`
- INDEX on `start_date`

**Check Constraints**:
- `status` IN ('ACTIVE', 'EXPIRED', 'TERMINATED')
- `payment_day` BETWEEN 1 AND 31
- `rent_amount` > 0
- `deposit_amount` >= 0

**Business Rules** (enforced in application):
- Only one ACTIVE lease per unit
- Only one ACTIVE lease per tenant

---

### 7. payments_rentschedule

**Purpose**: Monthly rent obligations for each lease

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| lease_id | UUID | FOREIGN KEY, NOT NULL | Parent lease |
| due_date | DATE | NOT NULL | Payment due date |
| amount_due | DECIMAL(12,2) | NOT NULL | Amount owed |
| amount_paid | DECIMAL(12,2) | DEFAULT 0 | Amount received |
| status | VARCHAR(20) | NOT NULL | Payment status |
| period_month | SMALLINT | NOT NULL | Month (1-12) |
| period_year | SMALLINT | NOT NULL | Year (e.g., 2026) |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `lease_id` → `tenants_lease.id` ON DELETE PROTECT

**Unique Constraints**:
- UNIQUE (`lease_id`, `period_month`, `period_year`)

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `lease_id`
- INDEX on `status`
- INDEX on `due_date`
- INDEX on (`period_month`, `period_year`)
- UNIQUE INDEX on (`lease_id`, `period_month`, `period_year`)

**Check Constraints**:
- `status` IN ('PENDING', 'PAID', 'LATE', 'PARTIALLY_PAID', 'WAIVED')
- `period_month` BETWEEN 1 AND 12
- `period_year` >= 2020
- `amount_due` > 0
- `amount_paid` >= 0
- `amount_paid` <= `amount_due`

---

### 8. payments_payment

**Purpose**: Immutable payment transaction records

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| rent_schedule_id | UUID | FOREIGN KEY, NOT NULL | Related schedule |
| amount | DECIMAL(12,2) | NOT NULL | Payment amount |
| payment_date | DATE | NOT NULL | Date received |
| payment_method | VARCHAR(20) | NOT NULL | Payment method |
| transaction_reference | VARCHAR(100) | | External reference |
| notes | TEXT | | Additional notes |
| recorded_by_id | INTEGER | FOREIGN KEY, NOT NULL | User who recorded |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `rent_schedule_id` → `payments_rentschedule.id` ON DELETE PROTECT
- `recorded_by_id` → `auth_user.id` ON DELETE PROTECT

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `rent_schedule_id`
- INDEX on `payment_date`
- INDEX on `payment_method`

**Check Constraints**:
- `payment_method` IN ('MTN_MOMO', 'AIRTEL_MONEY', 'ZAMTEL', 'CASH', 'OTHER')
- `amount` > 0

**Important**: Records are IMMUTABLE (no updates or deletes)

---

### 9. notifications_notification

**Purpose**: Outbound notification tracking

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique identifier |
| tenant_id | UUID | FOREIGN KEY, NOT NULL | Recipient tenant |
| rent_schedule_id | UUID | FOREIGN KEY, NULL | Related schedule |
| notification_type | VARCHAR(30) | NOT NULL | Notification type |
| channel | VARCHAR(20) | NOT NULL | WHATSAPP/SMS |
| message | TEXT | NOT NULL | Message content |
| status | VARCHAR(20) | NOT NULL | PENDING/SENT/FAILED |
| failure_reason | TEXT | | Error message |
| sent_at | TIMESTAMP | NULL | Delivery timestamp |
| created_at | TIMESTAMP | NOT NULL | Record creation |
| updated_at | TIMESTAMP | NOT NULL | Last update |

**Foreign Keys**:
- `tenant_id` → `tenants_tenant.id` ON DELETE CASCADE
- `rent_schedule_id` → `payments_rentschedule.id` ON DELETE SET NULL

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `tenant_id`
- INDEX on `rent_schedule_id`
- INDEX on `status`
- INDEX on `notification_type`
- INDEX on `created_at`

**Check Constraints**:
- `notification_type` IN ('REMINDER_DUE', 'REMINDER_LATE', 'PAYMENT_CONFIRMED')
- `channel` IN ('WHATSAPP', 'SMS')
- `status` IN ('PENDING', 'SENT', 'FAILED')

---

## Relationships

### Entity Relationship Summary

```
auth_user (1) ←→ (1) users_landlord
users_landlord (1) ←→ (N) properties_property
users_landlord (1) ←→ (N) tenants_tenant
properties_property (1) ←→ (N) properties_unit
properties_unit (1) ←→ (N) tenants_lease
tenants_tenant (1) ←→ (N) tenants_lease
tenants_lease (1) ←→ (N) payments_rentschedule
payments_rentschedule (1) ←→ (N) payments_payment
tenants_tenant (1) ←→ (N) notifications_notification
payments_rentschedule (1) ←→ (N) notifications_notification
auth_user (1) ←→ (N) payments_payment (recorded_by)
```

### Cascade Behavior

| Parent | Child | On Delete |
|--------|-------|-----------|
| auth_user | users_landlord | CASCADE |
| users_landlord | properties_property | CASCADE |
| users_landlord | tenants_tenant | CASCADE |
| properties_property | properties_unit | CASCADE |
| properties_unit | tenants_lease | PROTECT |
| tenants_tenant | tenants_lease | PROTECT |
| tenants_lease | payments_rentschedule | PROTECT |
| payments_rentschedule | payments_payment | PROTECT |
| tenants_tenant | notifications_notification | CASCADE |
| payments_rentschedule | notifications_notification | SET NULL |

**PROTECT**: Prevents deletion if child records exist  
**CASCADE**: Automatically deletes child records  
**SET NULL**: Sets foreign key to NULL

---

## Indexes

### Performance-Critical Indexes

```sql
-- Landlord data scoping
CREATE INDEX idx_property_landlord ON properties_property(landlord_id);
CREATE INDEX idx_tenant_landlord ON tenants_tenant(landlord_id);

-- Lease queries
CREATE INDEX idx_lease_unit ON tenants_lease(unit_id);
CREATE INDEX idx_lease_tenant ON tenants_lease(tenant_id);
CREATE INDEX idx_lease_status ON tenants_lease(status);

-- Payment queries
CREATE INDEX idx_schedule_lease ON payments_rentschedule(lease_id);
CREATE INDEX idx_schedule_status ON payments_rentschedule(status);
CREATE INDEX idx_schedule_due_date ON payments_rentschedule(due_date);
CREATE INDEX idx_schedule_period ON payments_rentschedule(period_month, period_year);

-- Payment history
CREATE INDEX idx_payment_schedule ON payments_payment(rent_schedule_id);
CREATE INDEX idx_payment_date ON payments_payment(payment_date);

-- Notifications
CREATE INDEX idx_notification_tenant ON notifications_notification(tenant_id);
CREATE INDEX idx_notification_status ON notifications_notification(status);
CREATE INDEX idx_notification_created ON notifications_notification(created_at);
```

---

## Constraints

### Unique Constraints

```sql
-- One landlord profile per user
ALTER TABLE users_landlord ADD CONSTRAINT unique_user_landlord UNIQUE (user_id);

-- No duplicate unit numbers in same property
ALTER TABLE properties_unit ADD CONSTRAINT unique_property_unit 
    UNIQUE (property_id, unit_number);

-- One schedule per lease per month
ALTER TABLE payments_rentschedule ADD CONSTRAINT unique_lease_period 
    UNIQUE (lease_id, period_month, period_year);
```

### Check Constraints

```sql
-- Unit status validation
ALTER TABLE properties_unit ADD CONSTRAINT check_unit_status 
    CHECK (status IN ('VACANT', 'OCCUPIED'));

-- Lease status validation
ALTER TABLE tenants_lease ADD CONSTRAINT check_lease_status 
    CHECK (status IN ('ACTIVE', 'EXPIRED', 'TERMINATED'));

-- Payment day range
ALTER TABLE tenants_lease ADD CONSTRAINT check_payment_day 
    CHECK (payment_day BETWEEN 1 AND 31);

-- Schedule status validation
ALTER TABLE payments_rentschedule ADD CONSTRAINT check_schedule_status 
    CHECK (status IN ('PENDING', 'PAID', 'LATE', 'PARTIALLY_PAID', 'WAIVED'));

-- Amount validations
ALTER TABLE properties_unit ADD CONSTRAINT check_rent_positive 
    CHECK (base_rent_amount > 0);

ALTER TABLE payments_rentschedule ADD CONSTRAINT check_amounts 
    CHECK (amount_paid >= 0 AND amount_paid <= amount_due);

ALTER TABLE payments_payment ADD CONSTRAINT check_payment_positive 
    CHECK (amount > 0);
```

---

## Sample Queries

### 1. Get all properties with occupancy rates

```sql
SELECT 
    p.id,
    p.name,
    p.city,
    COUNT(u.id) as total_units,
    COUNT(CASE WHEN u.status = 'OCCUPIED' THEN 1 END) as occupied_units,
    ROUND(
        COUNT(CASE WHEN u.status = 'OCCUPIED' THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(u.id), 0) * 100, 
        2
    ) as occupancy_rate
FROM properties_property p
LEFT JOIN properties_unit u ON u.property_id = p.id
WHERE p.landlord_id = :landlord_id
GROUP BY p.id, p.name, p.city
ORDER BY p.name;
```

### 2. Get outstanding rent schedules

```sql
SELECT 
    rs.id,
    t.full_name as tenant_name,
    u.unit_number,
    p.name as property_name,
    rs.due_date,
    rs.amount_due,
    rs.amount_paid,
    (rs.amount_due - rs.amount_paid) as outstanding,
    rs.status,
    CURRENT_DATE - rs.due_date as days_overdue
FROM payments_rentschedule rs
JOIN tenants_lease l ON l.id = rs.lease_id
JOIN tenants_tenant t ON t.id = l.tenant_id
JOIN properties_unit u ON u.id = l.unit_id
JOIN properties_property p ON p.id = u.property_id
WHERE p.landlord_id = :landlord_id
  AND rs.status IN ('PENDING', 'LATE', 'PARTIALLY_PAID')
ORDER BY rs.due_date ASC;
```

### 3. Get tenant payment history

```sql
SELECT 
    pay.payment_date,
    pay.amount,
    pay.payment_method,
    pay.transaction_reference,
    rs.period_month,
    rs.period_year,
    u.unit_number,
    p.name as property_name
FROM payments_payment pay
JOIN payments_rentschedule rs ON rs.id = pay.rent_schedule_id
JOIN tenants_lease l ON l.id = rs.lease_id
JOIN properties_unit u ON u.id = l.unit_id
JOIN properties_property p ON p.id = u.property_id
WHERE l.tenant_id = :tenant_id
ORDER BY pay.payment_date DESC;
```

### 4. Dashboard summary for current month

```sql
SELECT 
    COUNT(DISTINCT u.id) as total_units,
    COUNT(DISTINCT CASE WHEN u.status = 'OCCUPIED' THEN u.id END) as occupied_units,
    COUNT(DISTINCT CASE WHEN l.status = 'ACTIVE' THEN l.id END) as active_leases,
    COUNT(CASE WHEN rs.status = 'PAID' THEN 1 END) as paid_count,
    COUNT(CASE WHEN rs.status = 'PENDING' THEN 1 END) as pending_count,
    COUNT(CASE WHEN rs.status = 'LATE' THEN 1 END) as late_count,
    SUM(rs.amount_due) as total_expected,
    SUM(rs.amount_paid) as total_collected
FROM properties_property p
LEFT JOIN properties_unit u ON u.property_id = p.id
LEFT JOIN tenants_lease l ON l.unit_id = u.id AND l.status = 'ACTIVE'
LEFT JOIN payments_rentschedule rs ON rs.lease_id = l.id 
    AND rs.period_month = EXTRACT(MONTH FROM CURRENT_DATE)
    AND rs.period_year = EXTRACT(YEAR FROM CURRENT_DATE)
WHERE p.landlord_id = :landlord_id;
```

### 5. Find units available for lease

```sql
SELECT 
    u.id,
    u.unit_number,
    u.unit_type,
    u.base_rent_amount,
    p.name as property_name,
    p.city
FROM properties_unit u
JOIN properties_property p ON p.id = u.property_id
WHERE p.landlord_id = :landlord_id
  AND u.status = 'VACANT'
ORDER BY p.name, u.unit_number;
```

---

**Last Updated**: April 2026  
**Version**: 1.0.0
