# Railway Deployment Checklist

## Pre-Deployment ✅

- [ ] All code committed to GitHub repository
- [ ] `railway.toml` configuration file created
- [ ] `Procfile` for process management created
- [ ] `nixpacks.toml` for build configuration created
- [ ] Railway-specific settings file created (`config/settings/railway.py`)
- [ ] Dependencies updated in `requirements/base.txt`
- [ ] WSGI and manage.py updated for Railway environment detection

## Railway Setup 🚀

- [ ] Railway account created at [railway.app](https://railway.app)
- [ ] New project created from GitHub repository
- [ ] PostgreSQL database service added
- [ ] Environment variables configured:
  - [ ] `SECRET_KEY` (generate with `python -c "import secrets; print(secrets.token_urlsafe(50))"`)
  - [ ] `DJANGO_SETTINGS_MODULE=config.settings.railway`
  - [ ] Optional: Email settings (EMAIL_HOST, EMAIL_HOST_USER, etc.)
  - [ ] Optional: WhatsApp API settings

## Post-Deployment 🔧

- [ ] Application deployed successfully
- [ ] Database migrations completed
- [ ] Static files collected and serving
- [ ] Superuser account created
- [ ] Sample data loaded (optional)
- [ ] All pages loading correctly
- [ ] Login functionality working
- [ ] Database operations working

## Production Checklist 🔒

- [ ] Custom domain configured (optional)
- [ ] SSL certificate active
- [ ] Environment variables secured
- [ ] Database backups configured
- [ ] Monitoring and logging set up
- [ ] Error tracking configured

## Quick Commands

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(50))"

# Deploy to Railway (if using CLI)
railway login
railway init
railway up

# Run post-deployment setup
railway run python deploy_railway.py

# View logs
railway logs

# Run Django commands
railway run python manage.py createsuperuser
railway run python manage.py migrate
railway run python manage.py collectstatic
```

## Environment Variables Template

Copy these to your Railway project variables:

```
SECRET_KEY=your-generated-secret-key-here
DJANGO_SETTINGS_MODULE=config.settings.railway
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@rentflow.app
DJANGO_SUPERUSER_PASSWORD=your-secure-password
LOAD_SAMPLE_DATA=true
```

## Estimated Costs 💰

- **Basic Setup**: $5/month (Web service + PostgreSQL)
- **With Redis**: $10/month (Add Celery background tasks)
- **Bandwidth**: 100GB included, then $0.10/GB

## Support Resources 📚

- [Railway Documentation](https://docs.railway.app)
- [Railway Discord Community](https://discord.gg/railway)
- [Railway Status Page](https://status.railway.app)

---

**Ready to deploy?** Follow the detailed guide in `docs/RAILWAY_DEPLOYMENT.md`