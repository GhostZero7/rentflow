# RentFlow - Quick Setup Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.11+ installed
- PostgreSQL 13+ installed and running
- Git installed

### Step 1: Clone and Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd rentflow

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements/development.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# Minimum required:
# - SECRET_KEY (generate with: python -c "import secrets; print(secrets.token_urlsafe(50))")
# - DATABASE_URL (e.g., postgresql://user:password@localhost:5432/rentflow)
```

### Step 3: Setup Database

**Option A: Automatic Setup (Recommended)**

```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Run the setup script
setup.bat

# Or run PowerShell script directly:
powershell -ExecutionPolicy Bypass -File setup_db.ps1
```

The script will:
- Create the `rentflow` database
- Run all migrations
- Prompt you to create a superuser
- Show you next steps

**Option B: Manual Setup**

```bash
# Create database manually
psql -U postgres
# Enter password: Mulenga@2004
CREATE DATABASE rentflow;
\q

# Run migrations
python manage.py migrate
```

### Step 4: Create Admin User

```bash
python manage.py createsuperuser

# Follow prompts:
# - Username: admin (or your choice)
# - Email: your@email.com
# - Password: (choose a strong password)
```

### Step 5: Start the Server

```bash
python manage.py runserver
```

### Step 6: Access the Application

Open your browser and visit:

- **Web App**: http://localhost:8000/app/
- **Landing Page**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **GraphQL Endpoint**: http://localhost:8000/graphql/

---

## 📱 Using the Web Application

### First Login

1. Go to http://localhost:8000/app/login/
2. Enter your superuser credentials
3. You'll be redirected to the dashboard

### Create Your First Property

1. Click "Properties" in the sidebar
2. Click "Add Property"
3. Fill in:
   - Name: e.g., "Sunningdale Apartments"
   - Address: Full address
   - City: e.g., "Lusaka"
   - Country: e.g., "Zambia"
4. Click "Create Property"

### Add Units to Property

1. Click on your property
2. Click "Add Unit"
3. Fill in:
   - Unit Number: e.g., "A1"
   - Unit Type: FLAT, ROOM, HOUSE, or COMMERCIAL
   - Base Rent Amount: e.g., 3500
4. Click "Add Unit"
5. Repeat for all units

### Add a Tenant

1. Click "Tenants" in the sidebar
2. Click "Add Tenant"
3. Fill in tenant details:
   - Full Name
   - Phone Number (format: +260977123456)
   - National ID (optional)
   - Email (optional)
   - Emergency Contact (optional)
4. Click "Create Tenant"

### Create a Lease

1. Click "Tenants" in the sidebar
2. Click "Create Lease"
3. Select:
   - Unit (must be vacant)
   - Tenant (must not have active lease)
4. Fill in:
   - Rent Amount
   - Start Date
   - End Date (optional)
   - Payment Day (1-31)
   - Deposit Amount
5. Click "Create Lease"

**What happens automatically**:
- Unit marked as OCCUPIED
- 12 months of rent schedules generated
- Tenant can now receive notifications

### Record a Payment

1. Go to Dashboard or Payments
2. Find the outstanding rent schedule
3. Click "Record Payment"
4. Fill in:
   - Amount (can be partial)
   - Payment Date
   - Payment Method (MTN MoMo, Airtel Money, etc.)
   - Transaction Reference (from mobile money SMS)
   - Notes (optional)
5. Click "Record Payment"

**What happens automatically**:
- Payment recorded (immutable)
- Rent schedule updated
- WhatsApp confirmation sent to tenant (if configured)

---

## 🔧 Optional: Setup Celery for Notifications

### Start Redis (Required for Celery)

```bash
# Using Docker:
docker run -d -p 6379:6379 redis:7-alpine

# Or install Redis locally
```

### Start Celery Worker

```bash
# In a new terminal (keep server running):
celery -A config worker --loglevel=info
```

### Start Celery Beat (Scheduled Tasks)

```bash
# In another new terminal:
celery -A config beat --loglevel=info
```

**What Celery does**:
- Sends rent due reminders (3 days before)
- Sends late payment reminders (daily)
- Marks overdue schedules as LATE (daily at 1 AM)

---

## 📱 Setup WhatsApp Notifications (Optional)

### 1. Get WhatsApp Business API Access

1. Create Meta Business Account: https://business.facebook.com/
2. Apply for WhatsApp Business API access
3. Get approved (1-2 weeks)
4. Get your credentials:
   - Access Token
   - Phone Number ID

### 2. Configure in .env

```bash
NOTIFICATION_PROVIDER=whatsapp
WHATSAPP_ACCESS_TOKEN=your-token-here
WHATSAPP_PHONE_NUMBER_ID=your-phone-id-here
```

### 3. Test Notifications

1. Record a payment
2. Check tenant receives WhatsApp message
3. Check notification log in app

**Alternative: Use SMS**

```bash
# Africa's Talking SMS
NOTIFICATION_PROVIDER=sms
AT_API_KEY=your-api-key
AT_USERNAME=your-username
```

---

## 🐳 Using Docker (Alternative Setup)

### Quick Start with Docker

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your settings

# Start all services
docker-compose up --build

# In another terminal, run migrations
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser

# Access at http://localhost:8000/app/
```

**Docker includes**:
- Django web server
- PostgreSQL database
- Redis cache
- Celery worker
- Celery beat

---

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run specific app tests
pytest apps/payments/tests/ -v

# Run with coverage
pytest --cov=apps --cov-report=html

# View coverage report
open htmlcov/index.html
```

---

## 🔍 Troubleshooting

### Database Connection Error

```bash
# Check PostgreSQL is running
pg_isready

# Check database exists
psql -U postgres -l | grep rentflow

# Recreate database if needed
dropdb rentflow
createdb rentflow
python manage.py migrate
```

### Import Errors

```bash
# Ensure virtual environment is activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements/development.txt
```

### Port Already in Use

```bash
# Use different port
python manage.py runserver 8001

# Or kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:8000 | xargs kill -9
```

### Celery Not Working

```bash
# Check Redis is running
redis-cli ping  # Should return PONG

# Check Celery worker logs
celery -A config worker --loglevel=debug

# Check Celery beat logs
celery -A config beat --loglevel=debug
```

---

## 📚 Next Steps

1. **Read the Documentation**: Check `/docs` folder for complete guides
2. **Explore the API**: Visit http://localhost:8000/graphql/
3. **Customize**: Modify templates in `/templates` folder
4. **Deploy**: Follow `/docs/PRODUCTION_DEPLOYMENT.md`

---

## 🆘 Getting Help

- **Documentation**: `/docs` folder
- **GraphQL Endpoint**: http://localhost:8000/graphql/
- **Django Admin**: http://localhost:8000/admin/

---

**Happy renting! 🏠**
