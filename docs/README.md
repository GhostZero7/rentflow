# RentFlow Documentation

RentFlow is a Django application with a GraphQL API for property management, rent tracking, and tenant notifications.

The primary API entrypoint is:

- `POST /graphql/`

In development, you can explore the schema interactively at:

- `http://localhost:8000/graphql/`

---

## Documentation Index

### [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md)
- Architecture overview
- Domain boundaries
- Data flow and background jobs
- Service-layer patterns

### [REQUIREMENTS.md](REQUIREMENTS.md)
- Functional requirements
- Non-functional requirements
- Business rules
- User stories

### [WORKFLOW_GUIDE.md](WORKFLOW_GUIDE.md)
- End-to-end landlord workflows
- GraphQL query and mutation examples
- Authentication flow
- Payment and notification examples

### [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
- Table definitions
- Relationships
- Constraints and indexes
- Query reference

### [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md)
- Deployment steps
- Infrastructure guidance
- Monitoring and backup notes
- Production checklist

### [TOOLS_CHECKLIST.md](TOOLS_CHECKLIST.md)
- Supporting services
- Cost and tooling checklist

---

## Quick Start

1. Install dependencies: `pip install -r requirements/development.txt`
2. Configure `.env`
3. Run migrations: `python manage.py migrate`
4. Start the app: `python manage.py runserver`
5. Open:
- Web app: `http://localhost:8000/app/`
- GraphQL: `http://localhost:8000/graphql/`

---

## Technology Stack

- Django 4.2
- GraphQL with Graphene Django
- PostgreSQL
- Redis
- Celery and Celery Beat
- JWT authentication with Simple JWT

---

## Related References

- [Django Documentation](https://docs.djangoproject.com/)
- [Graphene Django Documentation](https://docs.graphene-python.org/projects/django/en/latest/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Version**: 1.0.0
**Last Updated**: April 2026
