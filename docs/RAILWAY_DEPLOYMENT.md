# Railway Deployment Guide for RentFlow

This guide walks you through deploying RentFlow to Railway, a modern hosting platform perfect for Django applications.

## Prerequisites

1. **Railway Account**: Sign up at [railway.app](https://railway.app)
2. **GitHub Repository**: Your RentFlow code should be in a GitHub repository
3. **Railway CLI** (optional): Install with `npm install -g @railway/cli`

## Step 1: Prepare Your Repository

Ensure these files are in your repository root:
- `railway.toml` ✅ (created)
- `Procfile` ✅ (created)  
- `nixpacks.toml` ✅ (created)
- `requirements/base.txt` ✅ (updated with Railway dependencies)
- `config/settings/railway.py` ✅ (created)

## Step 2: Create Railway Project

### Option A: Using Railway Dashboard (Recommended)

1. Go to [railway.app](https://railway.app) and sign in
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your RentFlow repository
5. Railway will automatically detect it's a Python/Django project

### Option B: Using Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Initialize project in your RentFlow directory
railway init

# Deploy
railway up
```

## Step 3: Add PostgreSQL Database

1. In your Railway project dashboard, click **"New Service"**
2. Select **"Database"** → **"PostgreSQL"**
3. Railway will automatically create a PostgreSQL instance
4. The `DATABASE_URL` environment variable will be automatically set

## Step 4: Configure Environment Variables

In your Railway project dashboard, go to **Variables** and add:

### Required Variables
```
SECRET_KEY=your-super-secret-django-key-here
DJANGO_SETTINGS_MODULE=config.settings.railway
```

### Optional Variables (for full functionality)
```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@rentflow.app

WHATSAPP_API_URL=https://your-whatsapp-api.com
WHATSAPP_API_TOKEN=your-whatsapp-token
```

### Generate SECRET_KEY
```python
# Run this in Python to generate a secure key
import secrets
print(secrets.token_urlsafe(50))
```

## Step 5: Add Redis (Optional - for Celery)

If you want background task processing:

1. Click **"New Service"** → **"Database"** → **"Redis"**
2. Railway will set the `REDIS_URL` environment variable automatically

## Step 6: Deploy

1. **Automatic Deployment**: Railway automatically deploys when you push to your main branch
2. **Manual Deployment**: Click **"Deploy"** in the Railway dashboard
3. **CLI Deployment**: Run `railway up` in your project directory

## Step 7: Run Initial Setup

After deployment, you need to create a superuser:

### Using Railway CLI
```bash
# Connect to your Railway project
railway login
railway link

# Run Django commands
railway run python manage.py createsuperuser
```

### Using Railway Dashboard
1. Go to your service in Railway dashboard
2. Click **"Settings"** → **"Environment"**
3. Add a one-time variable: `DJANGO_SUPERUSER_USERNAME=admin`
4. Add: `DJANGO_SUPERUSER_EMAIL=admin@example.com`
5. Add: `DJANGO_SUPERUSER_PASSWORD=your-password`
6. Redeploy the service
7. Remove these variables after first deployment

## Step 8: Load Sample Data (Optional)

```bash
# Using Railway CLI
railway run python load_mockup_data.py
```

## Step 9: Configure Custom Domain (Optional)

1. In Railway dashboard, go to **"Settings"** → **"Domains"**
2. Click **"Custom Domain"**
3. Add your domain (e.g., `rentflow.yourdomain.com`)
4. Update your DNS records as instructed
5. Add your domain to `ALLOWED_HOSTS` in `railway.py` settings

## Monitoring and Logs

### View Logs
```bash
# Using CLI
railway logs

# Or view in Railway dashboard under "Deployments"
```

### Monitor Performance
- Railway provides built-in metrics in the dashboard
- Monitor CPU, memory, and request metrics
- Set up alerts for downtime or performance issues

## Environment-Specific Settings

The `config/settings/railway.py` file includes:
- ✅ Production-ready security settings
- ✅ PostgreSQL database configuration
- ✅ Static file serving with WhiteNoise
- ✅ Email configuration
- ✅ Celery/Redis setup
- ✅ Proper logging configuration

## Troubleshooting

### Common Issues

**1. Static Files Not Loading**
```bash
# Ensure collectstatic runs during deployment
railway run python manage.py collectstatic --noinput
```

**2. Database Connection Issues**
- Verify `DATABASE_URL` is set in environment variables
- Check PostgreSQL service is running in Railway dashboard

**3. Secret Key Errors**
- Ensure `SECRET_KEY` environment variable is set
- Generate a new key if needed

**4. Migration Issues**
```bash
# Run migrations manually
railway run python manage.py migrate
```

### Getting Help

1. **Railway Documentation**: [docs.railway.app](https://docs.railway.app)
2. **Railway Discord**: Join their community for support
3. **Railway Status**: [status.railway.app](https://status.railway.app)

## Cost Estimation

Railway pricing (as of 2024):
- **Hobby Plan**: $5/month per service
- **PostgreSQL**: Included in service cost
- **Redis**: Additional $5/month if needed
- **Bandwidth**: 100GB included, then $0.10/GB

**Estimated monthly cost for RentFlow**: $5-10/month

## Security Checklist

- ✅ `DEBUG = False` in production
- ✅ `SECRET_KEY` set as environment variable
- ✅ `ALLOWED_HOSTS` properly configured
- ✅ HTTPS enforced with `SECURE_SSL_REDIRECT`
- ✅ Secure cookies enabled
- ✅ Database credentials managed by Railway
- ✅ Static files served securely

## Next Steps

After successful deployment:

1. **Test all functionality** on your Railway URL
2. **Set up monitoring** and alerts
3. **Configure backups** for your PostgreSQL database
4. **Set up CI/CD** for automated deployments
5. **Add custom domain** for production use

Your RentFlow application should now be live on Railway! 🚀

## Quick Deploy Commands

```bash
# One-time setup
git add .
git commit -m "Add Railway deployment configuration"
git push origin main

# Railway will automatically deploy from your main branch
```

Visit your Railway dashboard to see your deployment URL and monitor your application.