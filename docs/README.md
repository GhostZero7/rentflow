# RentFlow Documentation

Complete documentation for the RentFlow property management system.

---

## 📚 Documentation Index

### 1. [System Design & Architecture](SYSTEM_DESIGN.md)
**What it covers**:
- Overall system architecture and design principles
- Domain-Driven Design (DDD) approach
- Clean architecture layers
- Database relationships and entity diagrams
- Data flow and workflows
- Service layer patterns
- Notification system architecture
- Background task processing
- Security and authorization
- API design patterns
- Scalability considerations

**Read this if you want to**:
- Understand how the system is architected
- Learn about design patterns used
- See how components interact
- Understand data flow through the system

---

### 2. [Requirements Specification](REQUIREMENTS.md)
**What it covers**:
- Functional requirements (FR)
- Non-functional requirements (NFR)
- Business rules
- User stories organized by epic
- Security requirements
- Performance requirements
- Reliability requirements
- Maintainability requirements

**Read this if you want to**:
- Understand what the system does
- See all features and capabilities
- Learn business rules and constraints
- Review user stories and use cases

---

### 3. [Workflow Guide](WORKFLOW_GUIDE.md)
**What it covers**:
- Complete step-by-step workflows
- Initial setup and landlord registration
- Property and unit setup
- Tenant onboarding
- Lease creation process
- Payment recording workflow
- Automated reminder system
- Lease termination
- Dashboard monitoring
- Real-world examples with API requests/responses

**Read this if you want to**:
- Learn how to use the system
- See complete end-to-end workflows
- Understand API usage with examples
- Follow best practices for operations

---

### 4. [Database Schema Reference](DATABASE_SCHEMA.md)
**What it covers**:
- Complete table definitions
- Column specifications with types and constraints
- Foreign key relationships
- Indexes for performance
- Unique constraints
- Check constraints
- Sample SQL queries
- Entity relationship diagrams

**Read this if you want to**:
- Understand the database structure
- See all tables and columns
- Learn about relationships and constraints
- Write custom queries
- Optimize database performance

---

### 5. [Production Deployment Guide](PRODUCTION_DEPLOYMENT.md)
**What it covers**:
- Infrastructure requirements
- Deployment options (Docker, Kubernetes, PaaS, AWS)
- Environment configuration
- Database setup and optimization
- Application deployment
- Monitoring and logging setup
- Backup and recovery procedures
- Security hardening
- Performance optimization
- CI/CD pipeline setup
- Production checklist

**Read this if you want to**:
- Deploy to production
- Set up monitoring and logging
- Configure backups
- Optimize performance
- Implement security best practices
- Set up CI/CD

---

## 🚀 Quick Start Guide

### For Developers

1. **First time setup**:
   ```bash
   # Clone and install
   git clone <repo>
   cd rentflow
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements/development.txt
   
   # Configure
   cp .env.example .env
   # Edit .env with your settings
   
   # Setup database
   python manage.py migrate
   python manage.py createsuperuser
   
   # Run
   python manage.py runserver
   ```

2. **Read these docs in order**:
   - [System Design](SYSTEM_DESIGN.md) - Understand the architecture
   - [Database Schema](DATABASE_SCHEMA.md) - Learn the data model
   - [Workflow Guide](WORKFLOW_GUIDE.md) - See how it works

### For Product Managers

1. **Read these docs**:
   - [Requirements](REQUIREMENTS.md) - All features and capabilities
   - [Workflow Guide](WORKFLOW_GUIDE.md) - User workflows and examples

### For DevOps Engineers

1. **Read these docs**:
   - [Production Deployment](PRODUCTION_DEPLOYMENT.md) - Complete deployment guide
   - [System Design](SYSTEM_DESIGN.md) - Architecture overview

### For QA Engineers

1. **Read these docs**:
   - [Requirements](REQUIREMENTS.md) - What to test
   - [Workflow Guide](WORKFLOW_GUIDE.md) - Test scenarios
   - [Database Schema](DATABASE_SCHEMA.md) - Data validation

---

## 🎯 Common Tasks

### How do I...

**...understand how payments work?**
→ Read [Workflow Guide - Payment Recording](WORKFLOW_GUIDE.md#5-payment-recording)

**...deploy to production?**
→ Read [Production Deployment Guide](PRODUCTION_DEPLOYMENT.md)

**...understand the database structure?**
→ Read [Database Schema Reference](DATABASE_SCHEMA.md)

**...see all API endpoints?**
→ Read [Workflow Guide](WORKFLOW_GUIDE.md) for examples, or visit `/api/docs/` when running

**...understand business rules?**
→ Read [Requirements - Business Rules](REQUIREMENTS.md#-business-rules)

**...set up monitoring?**
→ Read [Production Deployment - Monitoring](PRODUCTION_DEPLOYMENT.md#monitoring--logging)

**...optimize performance?**
→ Read [Production Deployment - Performance](PRODUCTION_DEPLOYMENT.md#performance-optimization)

**...understand notifications?**
→ Read [System Design - Notification System](SYSTEM_DESIGN.md#-notification-system)

---

## 📊 System Overview

### What is RentFlow?

RentFlow is a production-ready Django REST API designed for African landlords to manage rental properties where rent is paid via mobile money (MTN MoMo, Airtel Money, Zamtel).

### Key Features

- **Property Management**: Manage multiple properties and units
- **Tenant Management**: Track tenant information and history
- **Lease Management**: Create and manage lease agreements
- **Payment Tracking**: Record mobile money payments
- **Automated Reminders**: WhatsApp/SMS notifications for rent due and late payments
- **Dashboard**: Real-time overview of occupancy and collections
- **Multi-tenancy**: Complete data isolation per landlord

### Technology Stack

- **Backend**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL 15
- **Cache/Queue**: Redis 7
- **Task Processing**: Celery + Celery Beat
- **Authentication**: JWT (Simple JWT)
- **API Documentation**: drf-spectacular (OpenAPI/Swagger)
- **Notifications**: WhatsApp Business API / Africa's Talking SMS

---

## 🔗 External Resources

### API Documentation
- **Swagger UI**: http://localhost:8000/api/docs/ (when running)
- **ReDoc**: http://localhost:8000/api/redoc/ (when running)

### Related Documentation
- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### Mobile Money APIs
- [MTN MoMo API](https://momodeveloper.mtn.com/)
- [Airtel Money API](https://developers.airtel.africa/)
- [Africa's Talking SMS](https://developers.africastalking.com/)
- [WhatsApp Business API](https://developers.facebook.com/docs/whatsapp)

---

## 📝 Documentation Standards

### Keeping Docs Updated

When making changes to the system:

1. **Code changes** → Update [System Design](SYSTEM_DESIGN.md)
2. **New features** → Update [Requirements](REQUIREMENTS.md) and [Workflow Guide](WORKFLOW_GUIDE.md)
3. **Database changes** → Update [Database Schema](DATABASE_SCHEMA.md)
4. **Deployment changes** → Update [Production Deployment](PRODUCTION_DEPLOYMENT.md)

### Documentation Versioning

All documentation includes:
- **Last Updated**: Date of last modification
- **Version**: Semantic version matching the application

---

## 🤝 Contributing

### Documentation Contributions

To improve documentation:

1. Identify gaps or outdated information
2. Create a branch: `git checkout -b docs/improve-workflow-guide`
3. Make changes to relevant .md files
4. Submit pull request with clear description
5. Tag with `documentation` label

### Documentation Style Guide

- Use clear, concise language
- Include code examples where applicable
- Use tables for structured data
- Include diagrams for complex concepts
- Keep sections focused and scannable
- Use consistent formatting

---

## 📞 Support

### Getting Help

- **Technical Issues**: Check [System Design](SYSTEM_DESIGN.md) and [Database Schema](DATABASE_SCHEMA.md)
- **Usage Questions**: Check [Workflow Guide](WORKFLOW_GUIDE.md)
- **Deployment Issues**: Check [Production Deployment](PRODUCTION_DEPLOYMENT.md)
- **Feature Requests**: Review [Requirements](REQUIREMENTS.md) first

---

## 📄 License

This documentation is part of the RentFlow project.

---

**Documentation Version**: 1.0.0  
**Last Updated**: April 2026  
**Maintained by**: RentFlow Development Team
