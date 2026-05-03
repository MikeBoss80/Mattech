# MatTech Platform - Multi-Tenant Website Builder

> A professional SaaS platform for creating and managing multiple business websites with Django.

## 🚀 Features

- ✅ **Multi-Tenant Architecture** - Each business has isolated data
- ✅ **Theme System** - Multiple customizable themes
- ✅ **Component-Based** - Modular features that can be enabled per business
- ✅ **Custom Features** - Unique functionality per client
- ✅ **Media Library** - Professional file management with storage limits
- ✅ **SEO Optimized** - Built-in SEO for each page
- ✅ **API First** - REST API ready for integrations
- ✅ **Docker Ready** - Easy deployment with Docker

## 📋 Requirements

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker (optional)

## 🛠️ Quick Start

### Option 1: Local Development

```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt

# Copy environment file
copy .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Option 2: Docker

```powershell
# Copy environment file
copy .env.example .env

# Build and run
docker-compose up --build

# In another terminal, run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
```

## 📂 Project Structure

```
MatTech/
├── apps/
│   ├── core/              # Base models and utilities
│   ├── tenants/           # Multi-tenant engine
│   ├── business/          # Business (tenant) model
│   ├── users/             # Custom user model
│   ├── themes/            # Theme system
│   ├── components/        # Modular components
│   ├── pages/             # Page content management
│   ├── media_library/     # File management
│   ├── forms_builder/     # Dynamic forms
│   ├── showcase/          # MatTech's own website
│   └── api/               # REST API
├── config/
│   ├── settings/          # Django settings (base, dev, prod)
│   ├── urls.py            # Main URL config
│   ├── urls_public.py     # Public URLs (showcase)
│   └── urls_tenant.py     # Tenant URLs (client sites)
├── templates/             # HTML templates
├── static/                # Static files
├── media/                 # Uploaded media (dev only)
├── docker/                # Docker configuration
├── requirements/          # Python dependencies
└── manage.py
```

## 🔑 Key Concepts

### Multi-Tenancy

Each `Business` represents one client's website. The `TenantMiddleware` detects which business the request is for based on:

1. Custom domain (e.g., `restaurante.com`)
2. Subdomain (e.g., `restaurante.mattech.com`)
3. Header (for API: `X-Tenant-Slug`)

### Components System

- **Component**: Reusable feature available in the platform
- **BusinessComponent**: Component activated for a specific business
- **CustomFeature**: 100% unique code for one business only

### Architecture Layers

1. **Presentation**: Templates, Views, API
2. **Application**: Services (business logic)
3. **Domain**: Models, Entities
4. **Infrastructure**: Database, Cache, Storage

## 🎨 Creating Your First Theme

1. Create theme in admin or via fixtures
2. Create template directory: `templates/themes/your_theme/`
3. Add theme files:
   - `base.html`
   - `page.html`
   - `components/`

## 👥 Creating a Business (Tenant)

```python
from apps.business.models import Business
from apps.users.models import User
from apps.themes.models import Theme

# Get owner and theme
owner = User.objects.first()
theme = Theme.objects.get(slug='modern_business')

# Create business
business = Business.objects.create(
    name="Restaurant La Guadalupana",
    slug="guadalupana",
    owner=owner,
    theme=theme,
    plan='professional'
)
```

## 🔐 Security

- CSRF protection enabled
- SQL injection protection (Django ORM)
- XSS protection
- Tenant isolation (no cross-tenant data leaks)
- Rate limiting (planned)

## 🌐 Environment Variables

See `.env.example` for all available configuration options.

## 📚 Documentation

- [Architecture](docs/architecture.md) - System architecture details
- [API Documentation](http://localhost:8000/api/docs/) - When running
- [Deployment](docs/deployment.md) - Production deployment guide

## 🧪 Testing

```powershell
# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific app tests
pytest apps/business/tests/
```

## 🚢 Deployment

### Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Change `SECRET_KEY`
- [ ] Configure PostgreSQL
- [ ] Setup Redis
- [ ] Configure S3/R2 for media storage
- [ ] Setup SSL certificates
- [ ] Configure domain DNS
- [ ] Enable Sentry for error tracking
- [ ] Setup backups

### Docker Production

```powershell
docker-compose -f docker-compose.prod.yml up -d
```

## 📝 License

Proprietary - © 2026 MatTech

## 🤝 Contributing

This is a private project. Contact the owner for collaboration.

## 📧 Support

For issues or questions, contact: admin@mattech.com

---

**Built with ❤️ using Django 5.0 and PostgreSQL**
