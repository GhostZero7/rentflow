# RentFlow — Production Deployment Guide

## 🚀 Production Infrastructure & Tools

This guide covers everything needed to deploy RentFlow to production.

---

## 📋 Table of Contents

1. [Infrastructure Requirements](#infrastructure-requirements)
2. [Deployment Options](#deployment-options)
3. [Environment Configuration](#environment-configuration)
4. [Database Setup](#database-setup)
5. [Application Deployment](#application-deployment)
6. [Monitoring & Logging](#monitoring--logging)
7. [Backup & Recovery](#backup--recovery)
8. [Security Hardening](#security-hardening)
9. [Performance Optimization](#performance-optimization)
10. [CI/CD Pipeline](#cicd-pipeline)

---

## Infrastructure Requirements

### Minimum Production Specs


**Web Server (Django + Gunicorn)**
- CPU: 2 vCPUs
- RAM: 4 GB
- Storage: 20 GB SSD
- OS: Ubuntu 22.04 LTS

**Database (PostgreSQL)**
- CPU: 2 vCPUs
- RAM: 4 GB
- Storage: 50 GB SSD (with auto-scaling)
- Version: PostgreSQL 15+

**Cache/Queue (Redis)**
- CPU: 1 vCPU
- RAM: 2 GB
- Storage: 10 GB
- Version: Redis 7+

**Celery Workers**
- CPU: 1 vCPU
- RAM: 2 GB
- Instances: 2+ (for redundancy)

### Recommended Production Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Server | Gunicorn + Nginx | WSGI server + reverse proxy |
| Database | PostgreSQL 15 | Primary data store |
| Cache | Redis 7 | Celery broker + caching |
| Task Queue | Celery | Async task processing |
| Scheduler | Celery Beat | Periodic tasks |
| Monitoring | Sentry | Error tracking |
| Logging | ELK Stack / CloudWatch | Centralized logging |
| Metrics | Prometheus + Grafana | Performance monitoring |
| Load Balancer | AWS ALB / Nginx | Traffic distribution |
| CDN | CloudFront / Cloudflare | Static file delivery |
| Storage | S3 / MinIO | Media file storage |

---

## Deployment Options

### Option 1: Docker Compose (Single Server)

**Best for**: Small deployments (< 1000 users)

**Pros**:
- Simple setup
- All services on one server
- Easy to manage

**Cons**:
- Single point of failure
- Limited scalability

**Setup**:
```bash
# Clone repository
git clone <repo-url>
cd rentflow

# Configure environment
cp .env.example .env
nano .env  # Edit production values

# Deploy
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py collectstatic --no-input
```

### Option 2: Kubernetes (Scalable)

**Best for**: Large deployments (> 1000 users)

**Pros**:
- Auto-scaling
- High availability
- Rolling updates
- Self-healing

**Cons**:
- Complex setup
- Higher cost

**Components**:
- Deployment: Django web pods (3+ replicas)
- Deployment: Celery worker pods (2+ replicas)
- Deployment: Celery beat pod (1 replica)
- StatefulSet: PostgreSQL (with persistent volume)
- StatefulSet: Redis (with persistent volume)
- Service: Load balancer for web pods
- Ingress: HTTPS termination

### Option 3: Platform as a Service (PaaS)

**Recommended Platforms**:
- **Heroku**: Easiest setup, higher cost
- **Railway**: Modern, affordable
- **Render**: Good balance of features and cost
- **DigitalOcean App Platform**: Simple, scalable

**Example: Heroku Deployment**
```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create rentflow-prod

# Add PostgreSQL
heroku addons:create heroku-postgresql:standard-0

# Add Redis
heroku addons:create heroku-redis:premium-0

# Set environment variables
heroku config:set DJANGO_ENV=production
heroku config:set SECRET_KEY=<your-secret-key>
heroku config:set NOTIFICATION_PROVIDER=whatsapp

# Deploy
git push heroku main

# Run migrations
heroku run python manage.py migrate
heroku run python manage.py createsuperuser

# Scale workers
heroku ps:scale web=2 worker=2
```

### Option 4: AWS (Enterprise)

**Services Used**:
- **ECS/Fargate**: Container orchestration
- **RDS PostgreSQL**: Managed database
- **ElastiCache Redis**: Managed cache
- **ALB**: Load balancing
- **S3**: Static/media files
- **CloudFront**: CDN
- **CloudWatch**: Logging/monitoring
- **Secrets Manager**: Credential management

---

## Environment Configuration

### Production .env Template

```bash
# Django Core
SECRET_KEY=<generate-with-python-secrets>
DEBUG=False
DJANGO_ENV=production
ALLOWED_HOSTS=api.rentflow.com,www.rentflow.com

# Database
DATABASE_URL=postgresql://user:password@db-host:5432/rentflow
DB_CONN_MAX_AGE=600

# Redis
REDIS_URL=redis://redis-host:6379/0

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000

# CORS
CORS_ALLOWED_ORIGINS=https://app.rentflow.com,https://www.rentflow.com

# Static Files
STATIC_URL=/static/
STATIC_ROOT=/app/staticfiles
MEDIA_URL=/media/
MEDIA_ROOT=/app/media

# AWS S3 (if using)
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
AWS_STORAGE_BUCKET_NAME=rentflow-media
AWS_S3_REGION_NAME=us-east-1

# Notifications
NOTIFICATION_PROVIDER=whatsapp
WHATSAPP_ACCESS_TOKEN=<meta-business-token>
WHATSAPP_PHONE_NUMBER_ID=<phone-id>

# SMS Fallback
AT_API_KEY=<africas-talking-key>
AT_USERNAME=<africas-talking-username>

# Monitoring
SENTRY_DSN=https://<key>@sentry.io/<project>
SENTRY_ENVIRONMENT=production

# Email (for admin notifications)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=noreply@rentflow.com
EMAIL_HOST_PASSWORD=<app-password>
```

### Generating SECRET_KEY

```python
# Run in Python shell
import secrets
print(secrets.token_urlsafe(50))
```

---

## Database Setup

### PostgreSQL Production Configuration

**postgresql.conf optimizations**:
```ini
# Memory
shared_buffers = 1GB
effective_cache_size = 3GB
work_mem = 16MB
maintenance_work_mem = 256MB

# Connections
max_connections = 100

# WAL
wal_buffers = 16MB
checkpoint_completion_target = 0.9

# Query Planner
random_page_cost = 1.1  # For SSD
effective_io_concurrency = 200
```

### Database Migrations

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load initial data (if any)
python manage.py loaddata initial_data.json
```

### Database Backup Strategy

**Daily Backups**:
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
DB_NAME="rentflow"

pg_dump -h localhost -U postgres $DB_NAME | gzip > $BACKUP_DIR/rentflow_$DATE.sql.gz

# Keep only last 30 days
find $BACKUP_DIR -name "rentflow_*.sql.gz" -mtime +30 -delete
```

**Automated with cron**:
```cron
0 2 * * * /usr/local/bin/backup.sh
```

---

## Application Deployment

### Docker Production Setup

**Dockerfile.prod**:
```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements/production.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Collect static files
RUN python manage.py collectstatic --no-input

# Create non-root user
RUN addgroup --system appgroup && \
    adduser --system --ingroup appgroup appuser && \
    chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "4", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
```

**docker-compose.prod.yml**:
```yaml
version: '3.9'

services:
  web:
    build:
      context: .
      dockerfile: Dockerfile.prod
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - static_volume:/app/staticfiles:ro
      - media_volume:/app/media:ro
      - ./ssl:/etc/nginx/ssl:ro
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - web
    restart: unless-stopped

  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: rentflow
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped

  celery_worker:
    build:
      context: .
      dockerfile: Dockerfile.prod
    command: celery -A config worker --loglevel=info --concurrency=4
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

  celery_beat:
    build:
      context: .
      dockerfile: Dockerfile.prod
    command: celery -A config beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  static_volume:
  media_volume:
```

### Nginx Configuration

**nginx.conf**:
```nginx
upstream django {
    server web:8000;
}

server {
    listen 80;
    server_name api.rentflow.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.rentflow.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    client_max_body_size 10M;

    location /static/ {
        alias /app/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /app/media/;
        expires 7d;
    }

    location / {
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

---

## Monitoring & Logging

### Sentry Integration

**Install**:
```bash
pip install sentry-sdk
```

**Configure** (config/settings/production.py):
```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration
from sentry_sdk.integrations.celery import CeleryIntegration

sentry_sdk.init(
    dsn=os.getenv('SENTRY_DSN'),
    integrations=[
        DjangoIntegration(),
        CeleryIntegration(),
    ],
    environment=os.getenv('SENTRY_ENVIRONMENT', 'production'),
    traces_sample_rate=0.1,
    send_default_pii=False,
)
```

### Logging Configuration

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/rentflow/django.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

### Health Check Endpoint

**Create** (core/views.py):
```python
from django.http import JsonResponse
from django.db import connection

def health_check(request):
    try:
        # Check database
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        # Check Redis
        from django.core.cache import cache
        cache.set('health_check', 'ok', 10)
        
        return JsonResponse({'status': 'healthy'})
    except Exception as e:
        return JsonResponse({'status': 'unhealthy', 'error': str(e)}, status=503)
```

**Add to urls.py**:
```python
path('health/', health_check, name='health_check'),
```

---

## Backup & Recovery

### Automated Backup Script

```bash
#!/bin/bash
# /usr/local/bin/rentflow-backup.sh

set -e

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/rentflow"
S3_BUCKET="s3://rentflow-backups"

# Database backup
pg_dump -h $DB_HOST -U $DB_USER $DB_NAME | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Media files backup
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /app/media

# Upload to S3
aws s3 cp $BACKUP_DIR/db_$DATE.sql.gz $S3_BUCKET/db/
aws s3 cp $BACKUP_DIR/media_$DATE.tar.gz $S3_BUCKET/media/

# Cleanup local backups older than 7 days
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

### Restore Procedure

```bash
# Restore database
gunzip -c backup.sql.gz | psql -h localhost -U postgres rentflow

# Restore media files
tar -xzf media_backup.tar.gz -C /app/media

# Run migrations (if needed)
python manage.py migrate

# Restart services
docker-compose restart
```

---

## Security Hardening

### SSL/TLS Configuration

**Using Let's Encrypt**:
```bash
# Install certbot
apt-get install certbot python3-certbot-nginx

# Obtain certificate
certbot --nginx -d api.rentflow.com

# Auto-renewal
certbot renew --dry-run
```

### Security Headers

**Add to nginx.conf**:
```nginx
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
add_header Content-Security-Policy "default-src 'self' https:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;
```

### Django Security Settings

```python
# config/settings/production.py

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
```

### Firewall Rules

```bash
# UFW (Ubuntu)
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw enable
```

---

## Performance Optimization

### Database Indexing

```python
# Add indexes to frequently queried fields
class Meta:
    indexes = [
        models.Index(fields=['landlord', 'status']),
        models.Index(fields=['due_date', 'status']),
        models.Index(fields=['period_month', 'period_year']),
    ]
```

### Redis Caching

```python
# Cache dashboard data
from django.core.cache import cache

def get_dashboard_summary(landlord):
    cache_key = f'dashboard_{landlord.id}'
    data = cache.get(cache_key)
    
    if data is None:
        data = landlord.get_dashboard_summary()
        cache.set(cache_key, data, 300)  # 5 minutes
    
    return data
```

### Gunicorn Tuning

```bash
# Calculate workers: (2 x CPU cores) + 1
gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 5 \
    --worker-class gevent \
    --worker-connections 1000 \
    --timeout 120 \
    --max-requests 1000 \
    --max-requests-jitter 50 \
    --access-logfile - \
    --error-logfile -
```

---

## CI/CD Pipeline

### GitHub Actions Example

**.github/workflows/deploy.yml**:
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements/development.txt
      - name: Run tests
        run: pytest --cov=apps
      - name: Run linting
        run: |
          flake8 apps/
          black --check apps/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /app/rentflow
            git pull origin main
            docker-compose -f docker-compose.prod.yml up -d --build
            docker-compose exec -T web python manage.py migrate
            docker-compose exec -T web python manage.py collectstatic --no-input
```

---

## Production Checklist

### Pre-Deployment
- [ ] Set DEBUG=False
- [ ] Configure SECRET_KEY
- [ ] Set ALLOWED_HOSTS
- [ ] Configure database connection
- [ ] Set up Redis
- [ ] Configure email backend
- [ ] Set up Sentry
- [ ] Configure WhatsApp API credentials
- [ ] Set up SSL certificates
- [ ] Configure static file storage
- [ ] Set up backup strategy

### Post-Deployment
- [ ] Run database migrations
- [ ] Create superuser
- [ ] Collect static files
- [ ] Test health check endpoint
- [ ] Verify Celery workers running
- [ ] Verify Celery beat running
- [ ] Test notification sending
- [ ] Test payment recording
- [ ] Monitor error logs
- [ ] Set up monitoring alerts

### Ongoing Maintenance
- [ ] Monitor server resources
- [ ] Review error logs daily
- [ ] Check backup success
- [ ] Monitor database size
- [ ] Review slow queries
- [ ] Update dependencies monthly
- [ ] Review security advisories
- [ ] Test disaster recovery

---

**Last Updated**: April 2026  
**Version**: 1.0.0
