# 🏠 RentFlow — Mobile Money Property Management System

A production-ready Django web application with a GraphQL API for African landlords managing rental properties
where rent is paid via mobile money (MTN MoMo, Airtel Money, Zamtel).

---

## 🚀 Quick Start (Local Development)

**Fastest way to get started**:

```bash
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Run automated setup
setup.bat
```

See **[QUICKSTART.md](QUICKSTART.md)** for complete guide.

---

### Manual Setup

### 1. Clone & set up environment

```bash
git clone <repo>
cd rentflow

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements/development.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set DB credentials and SECRET_KEY
```

### 3. Set up PostgreSQL database

```bash
createdb rentflow
```

### 4. Run migrations & start server

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**Access the application**:
- Web App: http://localhost:8000/app/
- Landing Page: http://localhost:8000/
- Admin Panel: http://localhost:8000/admin/
- GraphQL Endpoint: http://localhost:8000/graphql/

### 5. Start Celery (optional, for notifications)

```bash
# In a separate terminal:
celery -A config worker --loglevel=info

# In another terminal (scheduled tasks):
celery -A config beat --loglevel=info
```

---

## 🐳 Docker (Full Stack)

```bash
cp .env.example .env
docker-compose up --build
```

This starts:
- `web`          — Django + Gunicorn on port 8000
- `db`           — PostgreSQL 15
- `redis`        — Redis 7
- `celery_worker`— Async task processor
- `celery_beat`  — Scheduled task runner

---

## 🔔 Notification Providers

Set `NOTIFICATION_PROVIDER` in `.env`:

| Value | Behaviour |
|-------|-----------|
| `stub` | Logs to console — safe for development |
| `whatsapp` | Meta WhatsApp Business Cloud API |
| `sms` | Africa's Talking SMS |

---

## 🏗️ Project Structure

```
rentflow/
├── config/                  # Django project config
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── graphql/             # GraphQL schema, types, mutations, tests
│   ├── urls.py
│   └── celery.py
├── core/                    # Shared base classes & utilities
│   ├── models.py            # BaseModel (UUID + timestamps)
│   ├── exceptions.py        # Domain exceptions + DRF handler
│   ├── permissions.py       # IsLandlord permission
│   └── pagination.py
├── apps/
│   ├── users/               # Landlord auth & profile
│   ├── properties/          # Property & Unit management
│   ├── tenants/             # Tenant & Lease management
│   ├── payments/            # RentSchedule & Payment recording
│   └── notifications/       # WhatsApp/SMS notification dispatch
└── requirements/
    ├── base.txt
    ├── development.txt
    └── production.txt
```

---

## 🧪 Running Tests

```bash
pytest
pytest apps/payments/tests/ -v          # specific app
pytest --cov=apps --cov-report=html     # with coverage
```

---

## 📈 Key Features

- **Property Management**: Manage multiple properties and rental units
- **Tenant Tracking**: Complete tenant information and history
- **Lease Management**: Create and manage lease agreements
- **Payment Recording**: Track mobile money payments (MTN MoMo, Airtel Money, Zamtel)
- **Automated Reminders**: WhatsApp/SMS notifications for rent due and late payments
- **Dashboard**: Real-time overview of occupancy and rent collection
- **Multi-tenancy**: Complete data isolation per landlord

---

## 🌍 Supported Mobile Money Methods

- `MTN_MOMO` — MTN Mobile Money
- `AIRTEL_MONEY` — Airtel Money
- `ZAMTEL` — Zamtel Kwacha
- `CASH` — Cash payment
- `OTHER` — Other methods

---

---

## 📚 Complete Documentation

Comprehensive documentation is available in the `/docs` folder:

- **[System Design & Architecture](docs/SYSTEM_DESIGN.md)** - Architecture, design patterns, data flow
- **[Requirements Specification](docs/REQUIREMENTS.md)** - Functional & non-functional requirements
- **[Workflow Guide](docs/WORKFLOW_GUIDE.md)** - Step-by-step workflows with examples
- **[Database Schema](docs/DATABASE_SCHEMA.md)** - Complete database reference
- **[Production Deployment](docs/PRODUCTION_DEPLOYMENT.md)** - Deployment guide & tools
- **[Tools Checklist](docs/TOOLS_CHECKLIST.md)** - All services & costs for production

**Start here**: [Documentation Index](docs/README.md)

---

Built with ❤️ for African landlords.
