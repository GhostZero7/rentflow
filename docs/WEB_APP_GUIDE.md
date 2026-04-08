# RentFlow Web Application Guide

Complete guide to using the RentFlow web interface.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Dashboard](#dashboard)
3. [Properties Management](#properties-management)
4. [Tenants Management](#tenants-management)
5. [Payments](#payments)
6. [Notifications](#notifications)

---

## Getting Started

### Login

Access the web app at: http://localhost:8000/app/login/

Default credentials:
```
Username: admin
Password: admin123
```

After login, you'll be redirected to the dashboard.

---

## Dashboard

The dashboard provides an overview of your rental business:

### Key Metrics

- **Collected This Month**: Total rent collected in current month
- **Outstanding**: Total unpaid rent across all properties
- **Occupancy Rate**: Percentage of occupied units
- **Active Leases**: Number of current active leases

### Recent Activity

- **Recent Payments**: Last 10 payments received
- **Outstanding Rent**: Pending and late rent schedules

### Quick Actions

- Click "Record Payment" on any outstanding schedule
- View tenant details by clicking tenant names
- Navigate to properties, tenants, or payments sections

---

## Properties Management

### View Properties

Navigate to **Properties** from the sidebar to see all your properties.

Each property card shows:
- Property name and location
- Total units
- Occupancy rate
- Vacant units count

### Add New Property

1. Click "Add Property"
2. Fill in the form:
   - Name (e.g., "Sunset Apartments")
   - Address (full street address)
   - City
   - Country (defaults to Zambia)
3. Click "Create Property"

### View Property Details

Click on any property to see:
- All units in the property
- Unit status (Vacant/Occupied)
- Current tenants
- Rent amounts

### Add Units to Property

1. From property detail page, click "Add Unit"
2. Fill in:
   - Unit Number (e.g., "101", "A1")
   - Unit Type (Room, Flat, House, Commercial)
   - Monthly Rent Amount
3. Click "Add Unit"

---

## Tenants Management

### View Tenants

Navigate to **Tenants** to see all tenants.

The list shows:
- Tenant name and contact
- Current unit (if leased)
- Lease status
- Outstanding balance

### Add New Tenant

1. Click "Add Tenant"
2. Fill in personal information:
   - Full Name
   - Phone Number (format: +260977123456)
   - Email (optional)
   - National ID/Passport (optional)
3. Add emergency contact (optional):
   - Contact Name
   - Contact Phone
4. Click "Create Tenant"

### View Tenant Details

Click on any tenant to see:
- Active lease information
- Contact details
- Emergency contact
- Outstanding balance
- Complete payment history

### Create a Lease

1. Click "Create Lease" from tenants page
2. Select:
   - Unit (only vacant units shown)
   - Tenant (only tenants without active leases)
3. Fill in lease details:
   - Monthly Rent Amount
   - Start Date
   - End Date (leave blank for month-to-month)
   - Payment Due Day (1-28)
   - Security Deposit (optional)
4. Click "Create Lease"

The system automatically:
- Marks unit as occupied
- Generates 12 months of rent schedules
- Sets up payment tracking

### Terminate a Lease

1. Go to tenant detail page
2. Click "Terminate Lease"
3. Confirm termination

The system automatically:
- Marks lease as terminated
- Marks unit as vacant
- Stops generating future rent schedules

---

## Payments

### View Rent Schedules

Navigate to **Payments** to see all rent schedules.

### Filter Options

- **Status**: All, Pending, Paid, Late, Partially Paid
- **Month/Year**: Select specific period

### Schedule Status

- **Paid**: Full rent received
- **Partial**: Some payment received, balance remaining
- **Pending**: No payment yet, not overdue
- **Late**: Overdue, no payment received

### Record a Payment

1. Find the rent schedule
2. Click "Record Payment"
3. Fill in payment details:
   - Amount (can be partial)
   - Payment Date
   - Payment Method:
     - MTN MoMo
     - Airtel Money
     - Zamtel Kwacha
     - Cash
     - Other
   - Transaction Reference (optional)
   - Notes (optional)
4. Click "Record Payment"

The system automatically:
- Updates schedule status
- Calculates outstanding balance
- Sends WhatsApp confirmation (if configured)
- Updates dashboard metrics

### Partial Payments

You can record multiple partial payments:
1. Record first payment (e.g., 2000 ZMW)
2. Schedule status changes to "Partially Paid"
3. Record second payment (e.g., 1500 ZMW)
4. When total reaches rent amount, status changes to "Paid"

---

## Notifications

### View Notification Log

Navigate to **Notifications** to see all sent messages.

The log shows:
- Date and time sent
- Recipient name and phone
- Notification type (Payment Confirmation, Rent Reminder, etc.)
- Message content
- Delivery status (Sent, Pending, Failed)

### Automatic Notifications

RentFlow sends automatic WhatsApp messages for:
- Payment confirmations
- Rent reminders (3 days before due)
- Late payment notices

### Configuration

To enable notifications, see the setup guide in QUICKSTART.md.

---

## Tips and Best Practices

### Property Management

- Use clear unit numbering (101, 102, A1, B1)
- Keep property addresses complete and accurate
- Add all units before creating leases

### Tenant Management

- Always collect phone numbers (required for notifications)
- Add emergency contacts for safety
- Keep national ID records for verification

### Lease Management

- Set realistic payment due days (avoid month-end)
- Use security deposits to protect against damages
- Review lease terms before creation

### Payment Recording

- Record payments promptly
- Use transaction references for tracking
- Add notes for special circumstances
- Accept partial payments when necessary

### Dashboard Monitoring

- Check dashboard daily
- Follow up on late payments
- Monitor occupancy rates
- Track monthly collection trends

---

## Keyboard Shortcuts

- **Ctrl + /** - Focus search (when available)
- **Esc** - Close modals/dialogs
- **Tab** - Navigate form fields

---

## Mobile Access

The web app is responsive and works on mobile devices:
- Access from phone browser
- Same URL: http://your-server:8000/app/
- All features available
- Optimized for touch

---

## Troubleshooting

### Can't Login
- Verify username and password
- Check caps lock is off
- Reset password via admin panel if needed

### Property Not Showing
- Refresh the page
- Check you're logged in as correct user
- Verify property was created successfully

### Can't Create Lease
- Ensure unit is vacant
- Verify tenant has no active lease
- Check all required fields are filled

### Payment Not Recording
- Verify amount is positive
- Check schedule exists
- Ensure payment date is valid

### Notifications Not Sending
- Verify Redis is running
- Check Celery workers are active
- Confirm WhatsApp credentials in .env

---

## Support

For technical issues:
1. Check the logs: `python manage.py runserver` output
2. Review documentation in `/docs` folder
3. Check database connection
4. Verify all services are running

---

**Need more help? Check the other documentation files in `/docs`.**
