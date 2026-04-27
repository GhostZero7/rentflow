# 🚀 RentFlow - Quick Start

## One-Command Setup

```bash
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Run setup script
setup.bat

# 3. Load mockup data (optional)
python load_mockup_data.py
```

That's it! The script will:
- ✅ Create database `rentflow`
- ✅ Run all migrations
- ✅ Create superuser (admin/admin123)
- ✅ Create landlord profile
- ✅ Load sample data (if you run load_mockup_data.py)

---

## Access Your Application

After setup completes:

```bash
# Start the server
python manage.py runserver
```

Then open your browser:

| What | URL |
|------|-----|
| **Web App** | http://localhost:8000/app/ |
| Landing Page | http://localhost:8000/ |
| Admin Panel | http://localhost:8000/admin/ |
| GraphQL | http://localhost:8000/graphql/ |

---

## First Steps in the App

### Quick Start with Sample Data

If you ran `load_mockup_data.py`, you already have:
- 2 properties (Sunset Apartments, Green Valley Residences)
- 7 units (5 occupied, 2 vacant)
- 5 tenants with active leases
- Payment history and outstanding rent

Login with:
```
Username: admin
Password: admin123
```

### 1. Login
- Go to http://localhost:8000/app/login/
- Username: admin
- Password: admin123

### 2. Add a Property
- Click "Properties" → "Add Property"
- Fill in: Name, Address, City
- Click "Create Property"

### 3. Add Units
- Click on your property
- Click "Add Unit"
- Fill in: Unit Number, Type, Rent Amount
- Repeat for all units

### 4. Add a Tenant
- Click "Tenants" → "Add Tenant"
- Fill in: Name, Phone (+260977123456)
- Click "Create Tenant"

### 5. Create a Lease
- Click "Tenants" → "Create Lease"
- Select: Unit (vacant) and Tenant
- Fill in: Rent Amount, Start Date, Payment Day
- Click "Create Lease"
- ✨ 12 months of rent schedules auto-generated!

### 6. Record a Payment
- Go to "Dashboard" or "Payments"
- Find outstanding schedule
- Click "Record Payment"
- Fill in: Amount, Date, Method (MTN MoMo, etc.)
- Click "Record Payment"
- ✨ WhatsApp confirmation sent (if configured)!

---

## Database Credentials

Already configured in `.env`:

```
DB_NAME=rentflow
DB_USER=postgres
DB_PASSWORD=Mulenga@2004
DB_HOST=localhost
DB_PORT=5432
```

---

## Optional: Enable Notifications

### Start Redis (Required)
```bash
# Using Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### Start Celery Workers
```bash
# Terminal 1: Worker
celery -A config worker --loglevel=info

# Terminal 2: Beat (scheduled tasks)
celery -A config beat --loglevel=info
```

### Configure WhatsApp (Optional)
Edit `.env`:
```bash
NOTIFICATION_PROVIDER=whatsapp
WHATSAPP_ACCESS_TOKEN=your-token
WHATSAPP_PHONE_NUMBER_ID=your-phone-id
```

---

## Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
pg_isready

# Test connection
psql -U postgres -d rentflow
# Password: Mulenga@2004
```

### Port 8000 Already in Use
```bash
# Use different port
python manage.py runserver 8001
```

### Virtual Environment Not Activated
```bash
# Activate it first
venv\Scripts\activate

# Then run setup again
setup.bat
```

---

## Need Help?

- **Full Setup Guide**: See `SETUP.md`
- **Documentation**: Check `/docs` folder
- **GraphQL Endpoint**: http://localhost:8000/graphql/

---

**Happy renting! 🏠**
