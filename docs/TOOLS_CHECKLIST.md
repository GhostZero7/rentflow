# RentFlow — Production Tools & Services Checklist

## 🛠️ Complete Tools & Services Required for Production

This checklist covers all tools, services, and accounts needed to run RentFlow in production.

---

## ✅ Essential Infrastructure

### 1. Server/Hosting

**Choose ONE option**:

#### Option A: Cloud VPS (Recommended for small-medium scale)
- [ ] **DigitalOcean Droplet** ($24/month for 4GB RAM)
  - Account: https://www.digitalocean.com/
  - Specs: 2 vCPUs, 4GB RAM, 80GB SSD
  
- [ ] **Linode** ($24/month for 4GB RAM)
  - Account: https://www.linode.com/
  - Similar specs to DigitalOcean
  
- [ ] **Vultr** ($24/month for 4GB RAM)
  - Account: https://www.vultr.com/
  - Similar specs to DigitalOcean

#### Option B: Platform as a Service (Easiest setup)
- [ ] **Heroku** ($25-50/month)
  - Account: https://www.heroku.com/
  - Includes: Web dyno, PostgreSQL, Redis
  
- [ ] **Railway** ($20-40/month)
  - Account: https://railway.app/
  - Modern, developer-friendly
  
- [ ] **Render** ($25-45/month)
  - Account: https://render.com/
  - Good balance of features and cost

#### Option C: AWS (Enterprise scale)
- [ ] **AWS Account**
  - Account: https://aws.amazon.com/
  - Services: ECS, RDS, ElastiCache, ALB, S3
  - Cost: $100-300/month depending on scale

---

## 💾 Database

### PostgreSQL Database

**Choose ONE option**:

#### Option A: Managed Database (Recommended)
- [ ] **DigitalOcean Managed PostgreSQL** ($15/month)
  - Automated backups
  - High availability
  - Easy scaling
  
- [ ] **AWS RDS PostgreSQL** ($30-100/month)
  - Enterprise features
  - Multi-AZ deployment
  - Automated backups
  
- [ ] **Heroku PostgreSQL** (Included in dyno cost)
  - Standard plan: $50/month
  - 64GB storage

#### Option B: Self-Managed (Lower cost, more work)
- [ ] **PostgreSQL 15** on same VPS
  - Free (included in VPS cost)
  - Requires manual backup setup
  - Requires manual optimization

**Required Tools**:
- [ ] **pgAdmin** (Database management GUI)
  - Download: https://www.pgadmin.org/
  - Free, open-source
  
- [ ] **pg_dump** (Backup tool)
  - Included with PostgreSQL
  - For automated backups

---

## 🔄 Cache & Message Queue

### Redis

**Choose ONE option**:

#### Option A: Managed Redis (Recommended)
- [ ] **DigitalOcean Managed Redis** ($15/month)
  - Automated backups
  - High availability
  
- [ ] **AWS ElastiCache Redis** ($20-50/month)
  - Enterprise features
  - Multi-AZ deployment
  
- [ ] **Heroku Redis** ($15/month)
  - Premium plan
  - Easy integration

#### Option B: Self-Managed
- [ ] **Redis 7** on same VPS
  - Free (included in VPS cost)
  - Requires manual configuration

---

## 🔐 SSL/TLS Certificates

### HTTPS Setup

- [ ] **Let's Encrypt** (Free, recommended)
  - Tool: Certbot
  - Install: `apt-get install certbot python3-certbot-nginx`
  - Auto-renewal included
  
- [ ] **Cloudflare SSL** (Free)
  - Account: https://www.cloudflare.com/
  - Includes CDN and DDoS protection
  
- [ ] **AWS Certificate Manager** (Free with AWS)
  - Automatic renewal
  - Integrated with ALB

---

## 📧 Email Service

### For Admin Notifications & Password Resets

**Choose ONE option**:

- [ ] **SendGrid** (Free tier: 100 emails/day)
  - Account: https://sendgrid.com/
  - Easy SMTP integration
  
- [ ] **Mailgun** (Free tier: 5,000 emails/month)
  - Account: https://www.mailgun.com/
  - Good deliverability
  
- [ ] **AWS SES** ($0.10 per 1,000 emails)
  - Account: AWS Console
  - Very cheap at scale
  
- [ ] **Gmail SMTP** (Free, limited)
  - Use existing Gmail account
  - Limited to 500 emails/day

---

## 📱 Notification Services

### WhatsApp Business API

- [ ] **Meta Business Account**
  - Account: https://business.facebook.com/
  - Required for WhatsApp API
  
- [ ] **WhatsApp Business API Access**
  - Apply: https://developers.facebook.com/docs/whatsapp
  - Approval process: 1-2 weeks
  - Cost: $0.005-0.02 per message (varies by country)
  
- [ ] **WhatsApp Phone Number**
  - Dedicated business phone number
  - Cannot be used for personal WhatsApp

**Alternative/Fallback**:

- [ ] **Africa's Talking SMS** (Recommended for Africa)
  - Account: https://africastalking.com/
  - Cost: $0.01-0.05 per SMS (varies by country)
  - Covers: Kenya, Uganda, Tanzania, Rwanda, Zambia, etc.
  
- [ ] **Twilio SMS** (Global)
  - Account: https://www.twilio.com/
  - Cost: $0.0075 per SMS (US)
  - Higher cost in Africa

---

## 📊 Monitoring & Error Tracking

### Error Tracking (Required)

- [ ] **Sentry** (Free tier: 5,000 events/month)
  - Account: https://sentry.io/
  - Real-time error tracking
  - Performance monitoring
  - Recommended: Developer plan ($26/month)

### Application Monitoring (Recommended)

- [ ] **New Relic** (Free tier available)
  - Account: https://newrelic.com/
  - APM and infrastructure monitoring
  
- [ ] **Datadog** (Free tier: 5 hosts)
  - Account: https://www.datadoghq.com/
  - Comprehensive monitoring
  
- [ ] **AWS CloudWatch** (Included with AWS)
  - Logs and metrics
  - Alarms and dashboards

### Uptime Monitoring (Recommended)

- [ ] **UptimeRobot** (Free tier: 50 monitors)
  - Account: https://uptimerobot.com/
  - 5-minute checks
  - Email/SMS alerts
  
- [ ] **Pingdom** ($10/month)
  - Account: https://www.pingdom.com/
  - More detailed monitoring

---

## 🔒 Security Tools

### Secrets Management

- [ ] **AWS Secrets Manager** ($0.40 per secret/month)
  - Automatic rotation
  - Integrated with AWS services
  
- [ ] **HashiCorp Vault** (Free, self-hosted)
  - Open-source
  - Requires setup and maintenance
  
- [ ] **Environment Variables** (Basic, free)
  - Store in .env file
  - Use with caution in production

### Firewall

- [ ] **UFW** (Ubuntu Firewall - Free)
  - Included with Ubuntu
  - Basic firewall rules
  
- [ ] **Cloudflare** (Free tier)
  - DDoS protection
  - Web Application Firewall (WAF)
  
- [ ] **AWS WAF** ($5/month + usage)
  - Advanced protection
  - Custom rules

### SSL/Security Scanning

- [ ] **SSL Labs** (Free)
  - Test: https://www.ssllabs.com/ssltest/
  - Check SSL configuration
  
- [ ] **Security Headers** (Free)
  - Test: https://securityheaders.com/
  - Check security headers

---

## 📦 Storage

### Static & Media Files

**Choose ONE option**:

#### Option A: Object Storage (Recommended)
- [ ] **AWS S3** ($0.023 per GB/month)
  - Account: AWS Console
  - Highly reliable
  - Integrated with CloudFront CDN
  
- [ ] **DigitalOcean Spaces** ($5/month for 250GB)
  - S3-compatible
  - Includes CDN
  
- [ ] **Backblaze B2** ($0.005 per GB/month)
  - Cheapest option
  - S3-compatible

#### Option B: Local Storage (Simpler, limited)
- [ ] **Server Disk** (Free, included in VPS)
  - Store on same server
  - Requires backup strategy
  - Not scalable

### CDN (Optional but Recommended)

- [ ] **Cloudflare** (Free tier)
  - Account: https://www.cloudflare.com/
  - Global CDN
  - DDoS protection
  
- [ ] **AWS CloudFront** ($0.085 per GB)
  - Integrated with S3
  - Low latency
  
- [ ] **DigitalOcean Spaces CDN** (Included)
  - Included with Spaces
  - Good for small-medium scale

---

## 🔄 CI/CD Tools

### Version Control (Required)

- [ ] **GitHub** (Free for public repos)
  - Account: https://github.com/
  - Includes GitHub Actions (CI/CD)
  
- [ ] **GitLab** (Free tier)
  - Account: https://gitlab.com/
  - Includes GitLab CI/CD
  
- [ ] **Bitbucket** (Free tier)
  - Account: https://bitbucket.org/
  - Includes Pipelines

### CI/CD Pipeline (Recommended)

- [ ] **GitHub Actions** (Free for public repos)
  - 2,000 minutes/month for private repos
  - Integrated with GitHub
  
- [ ] **GitLab CI/CD** (Free tier: 400 minutes/month)
  - Integrated with GitLab
  
- [ ] **CircleCI** (Free tier: 6,000 minutes/month)
  - Account: https://circleci.com/
  - Easy setup

---

## 📈 Analytics & Logging

### Centralized Logging (Recommended)

- [ ] **Papertrail** (Free tier: 50MB/month)
  - Account: https://www.papertrail.com/
  - Easy log aggregation
  
- [ ] **Loggly** (Free tier: 200MB/day)
  - Account: https://www.loggly.com/
  - Log analysis
  
- [ ] **AWS CloudWatch Logs** (Pay per GB)
  - Integrated with AWS
  - $0.50 per GB ingested
  
- [ ] **ELK Stack** (Free, self-hosted)
  - Elasticsearch + Logstash + Kibana
  - Requires significant resources

### Application Analytics (Optional)

- [ ] **Google Analytics** (Free)
  - Account: https://analytics.google.com/
  - For web frontend (if applicable)
  
- [ ] **Mixpanel** (Free tier: 100,000 events/month)
  - Account: https://mixpanel.com/
  - User behavior analytics

---

## 🔧 Development Tools

### Local Development

- [ ] **Docker Desktop** (Free)
  - Download: https://www.docker.com/products/docker-desktop
  - For local testing
  
- [ ] **Postman** (Free)
  - Download: https://www.postman.com/
  - API testing
  
- [ ] **DBeaver** (Free)
  - Download: https://dbeaver.io/
  - Database management
  
- [ ] **VS Code** (Free)
  - Download: https://code.visualstudio.com/
  - Code editor

### Testing Tools

- [ ] **pytest** (Free, included)
  - Python testing framework
  
- [ ] **pytest-cov** (Free, included)
  - Code coverage reporting
  
- [ ] **factory-boy** (Free, included)
  - Test data generation

---

## 💰 Cost Estimation

### Minimum Production Setup (Small Scale)

| Service | Provider | Cost/Month |
|---------|----------|------------|
| VPS Server | DigitalOcean | $24 |
| Managed PostgreSQL | DigitalOcean | $15 |
| Managed Redis | DigitalOcean | $15 |
| SSL Certificate | Let's Encrypt | $0 |
| Email Service | SendGrid | $0 (free tier) |
| WhatsApp API | Meta | ~$10 (usage-based) |
| Error Tracking | Sentry | $0 (free tier) |
| Uptime Monitoring | UptimeRobot | $0 (free tier) |
| Storage | DigitalOcean Spaces | $5 |
| **Total** | | **~$69/month** |

### Recommended Production Setup (Medium Scale)

| Service | Provider | Cost/Month |
|---------|----------|------------|
| VPS Server | DigitalOcean | $48 (8GB RAM) |
| Managed PostgreSQL | DigitalOcean | $30 (4GB RAM) |
| Managed Redis | DigitalOcean | $15 |
| SSL Certificate | Let's Encrypt | $0 |
| Email Service | SendGrid | $15 (Essentials) |
| WhatsApp API | Meta | ~$50 (usage-based) |
| Error Tracking | Sentry | $26 (Developer) |
| Uptime Monitoring | UptimeRobot | $0 (free tier) |
| Storage + CDN | DigitalOcean Spaces | $5 |
| Backups | DigitalOcean | $10 |
| **Total** | | **~$199/month** |

### Enterprise Setup (Large Scale)

| Service | Provider | Cost/Month |
|---------|----------|------------|
| Container Orchestration | AWS ECS | $50 |
| Database | AWS RDS (Multi-AZ) | $100 |
| Cache | AWS ElastiCache | $50 |
| Load Balancer | AWS ALB | $20 |
| Storage | AWS S3 | $20 |
| CDN | AWS CloudFront | $30 |
| Email Service | AWS SES | $10 |
| WhatsApp API | Meta | ~$200 (usage-based) |
| Error Tracking | Sentry | $80 (Team) |
| Monitoring | Datadog | $15 per host |
| Backups | AWS Backup | $20 |
| **Total** | | **~$595/month** |

---

## 📋 Setup Priority Order

### Phase 1: Core Infrastructure (Week 1)
1. ✅ Server/Hosting account
2. ✅ PostgreSQL database
3. ✅ Redis cache
4. ✅ SSL certificate
5. ✅ Domain name

### Phase 2: Application Deployment (Week 1-2)
6. ✅ Deploy application
7. ✅ Configure environment variables
8. ✅ Run database migrations
9. ✅ Set up Nginx/reverse proxy
10. ✅ Configure firewall

### Phase 3: Monitoring & Security (Week 2)
11. ✅ Sentry error tracking
12. ✅ Uptime monitoring
13. ✅ Backup automation
14. ✅ Security headers
15. ✅ SSL configuration

### Phase 4: Notifications (Week 2-3)
16. ✅ Email service
17. ✅ WhatsApp Business API (or SMS fallback)
18. ✅ Test notification delivery

### Phase 5: Optimization (Week 3-4)
19. ✅ CDN setup
20. ✅ Database optimization
21. ✅ Caching strategy
22. ✅ Performance monitoring

### Phase 6: CI/CD (Week 4)
23. ✅ Git repository
24. ✅ CI/CD pipeline
25. ✅ Automated testing
26. ✅ Automated deployment

---

## 🎯 Quick Start Recommendations

### For Beginners (Easiest)
- **Hosting**: Heroku or Railway
- **Database**: Included with hosting
- **Notifications**: Africa's Talking SMS (skip WhatsApp initially)
- **Monitoring**: Sentry free tier
- **Total Cost**: ~$50-75/month

### For Intermediate (Best Value)
- **Hosting**: DigitalOcean VPS
- **Database**: DigitalOcean Managed PostgreSQL
- **Notifications**: WhatsApp Business API
- **Monitoring**: Sentry + UptimeRobot
- **Total Cost**: ~$70-100/month

### For Advanced (Full Control)
- **Hosting**: AWS ECS/Fargate
- **Database**: AWS RDS
- **Notifications**: WhatsApp + SMS fallback
- **Monitoring**: Datadog + Sentry
- **Total Cost**: ~$200-500/month

---

## 📞 Support & Resources

### Getting Accounts
- Most services offer free trials
- Use business email for professional accounts
- Keep all credentials in password manager (1Password, LastPass)

### Learning Resources
- DigitalOcean Tutorials: https://www.digitalocean.com/community/tutorials
- AWS Documentation: https://docs.aws.amazon.com/
- Django Deployment: https://docs.djangoproject.com/en/4.2/howto/deployment/

---

**Last Updated**: April 2026  
**Version**: 1.0.0
