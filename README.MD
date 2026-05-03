📄 Documento de Planeación Técnica
Proyecto: Plataforma Multi-Tenant de Presencia Digital para PYMES
1️⃣ Visión del Proyecto

Desarrollar una plataforma SaaS basada en:

Backend con Django

Arquitectura multi-tenant

Enfoque modular

Programación Orientada a Objetos estricta

Diseño limpio y escalable

Hosting centralizado

Gestión de múltiples negocios en una sola aplicación

El sistema permitirá crear y administrar páginas web profesionales para pequeños negocios, con posibilidad de evolucionar hacia funcionalidades tipo ERP.

2️⃣ Objetivos Técnicos

Construir una arquitectura monolítica modular.

Implementar multi-tenancy desde el inicio.

Mantener separación clara entre capas.

Aplicar principios SOLID.

Diseñar el modelo de datos pensando en escalabilidad.

Preparar la base para convertirlo en SaaS.


 PostgreSQL




👉 Recomiendo PostgreSQL

¿Por qué?

Mejor soporte para multi-tenant avanzado (schemas).

Mejor manejo de JSON.

Mejor rendimiento en consultas complejas.

Más usado en SaaS modernos.

Integración muy sólida con Django.

 PostgreSQL es más profesional para este tipo de producto.

📌 Decisión recomendada:

Si no tienes limitaciones → usa PostgreSQL.


4️⃣ Arquitectura General
Tipo de Arquitectura

Monolito modular multi-tenant.

Capas del Sistema
1️⃣ Capa de Presentación

Templates

Vistas

API REST futura

2️⃣ Capa de Aplicación

Servicios (business logic)

Validaciones

Orquestación

3️⃣ Capa de Dominio

Modelos

Entidades

Reglas de negocio

4️⃣ Capa de Infraestructura

Base de datos

Middleware

Autenticación

Configuración

5️⃣ Estructura Inicial del Proyecto
core/
tenants/
business/
services/
pages/
contacts/
users/
billing/ (futuro)
shared/
📁 core

Configuración global, settings, middleware.

📁 tenants

Gestión multi-tenant.

📁 business

Modelo principal Business.

📁 services

Servicios que ofrece cada negocio.

📁 pages

Contenido editable del sitio.

📁 contacts

Formularios y leads.

📁 users

Usuarios por negocio.

📁 shared

Utilidades comunes.

6️⃣ Diseño Multi-Tenant Profesional
Modelo Principal
class Business(models.Model):
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
Todas las entidades deben heredar de:
class TenantAwareModel(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE)

    class Meta:
        abstract = True

Y luego:

class Service(TenantAwareModel):
    name = models.CharField(max_length=255)

Eso mantiene consistencia.

7️⃣ Principios de Programación a Aplicar
✔ Programación Orientada a Objetos

Encapsulación

Herencia controlada

Polimorfismo

Abstracción

✔ Principios SOLID

S — Single Responsibility

O — Open/Closed

L — Liskov

I — Interface Segregation

D — Dependency Inversion

✔ Separación de responsabilidades

Nunca poner lógica de negocio en views.

Crear:

services_layer/

Ejemplo:

class BusinessService:
    def create_business(self, data):
        ...

Eso es arquitectura profesional.

8️⃣ Middleware Multi-Tenant

Se debe crear:

Middleware que detecte dominio

Inyecte request.business

Bloquee acceso si no existe tenant

Eso evita errores de filtrado manual.

9️⃣ Seguridad

Autenticación por negocio

Validación estricta de tenant

Protección CSRF

HTTPS obligatorio

Separación de permisos por rol

🔟 Preparación para Escalabilidad

Desde el inicio:

Dockerizar el proyecto

Variables de entorno

Separar settings dev/prod

Logging estructurado

Preparar para Redis (futuro)

11️⃣ Roadmap Inicial Técnico
Fase 1

Setup proyecto

Modelo Business

Middleware tenant

Modelo Service

Página básica renderizada por tenant

Fase 2

Panel administrativo

CRUD servicios

Formulario de contacto

Gestión de usuarios por negocio

Fase 3

Plantillas configurables

Subdominios automáticos

Suscripciones

🧠 Mentalidad Desde el Día 1

No estás construyendo páginas web.

Estás construyendo:

Infraestructura de presencia digital multi-empresa.

Eso cambia cómo escribes código.

🔥 Pregunta crítica ahora

¿Quieres que el siguiente paso sea:

---

# 🎯 ANÁLISIS Y RECOMENDACIONES PROFESIONALES

## ⚠️ CAMBIOS CRÍTICOS ANTES DE INICIAR

### 1️⃣ Estrategia Multi-Tenant Definitiva

**PROBLEMA ACTUAL:** No defines claramente el modelo multi-tenant.

**RECOMENDACIÓN:**
Usar **Django Tenants** con **PostgreSQL Schemas** (enfoque profesional):

```python
# Cada Business tiene su propio schema en PostgreSQL
# Ventajas:
# - Aislamiento total de datos
# - Backups por cliente
# - Mejor rendimiento
# - Escalabilidad real
# - Migración independiente por tenant
```

**ALTERNATIVA (más simple para MVP):**
Shared Database con Foreign Keys (tu enfoque actual TenantAwareModel)

**📌 DECISIÓN RECOMENDADA:**
- **INICIAR con Shared Database** (más rápido, menos complejo)
- **MIGRAR a Schemas** cuando tengas >50 clientes
- Abstraer desde el inicio para facilitar migración

---

### 2️⃣ Separación: Plataforma vs Showcase

**NUEVO CONCEPTO CRÍTICO:**

Tienes 2 productos diferentes:

```
1. PLATAFORMA (Backend/Admin)
   └─ Donde tú y clientes gestionan sus sitios
   
2. SITIO SHOWCASE (tu página web)
   └─ Donde muestras TU servicio a clientes potenciales
```

**ARQUITECTURA RECOMENDADA:**

```
mattech/                    # Proyecto principal Django
├── apps/
│   ├── core/              # Configuración global
│   ├── tenants/           # Multi-tenant engine
│   ├── business/          # Modelo Business
│   ├── pages/             # Sistema de páginas
│   ├── themes/            # ⚡ NUEVO: Sistema de plantillas
│   ├── media_library/     # ⚡ NUEVO: Gestión de archivos
│   ├── forms_builder/     # ⚡ NUEVO: Constructor de formularios
│   ├── showcase/          # ⚡ NUEVO: TU sitio web demo
│   └── api/               # ⚡ NUEVO: API REST desde el inicio
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py
│   └── wsgi.py
├── services_layer/         # Lógica de negocio
├── domain/                 # Entidades y reglas
├── infrastructure/         # DB, cache, storage
├── tests/                  # Tests organizados
├── docker/
├── docs/
└── manage.py
```

---

### 3️⃣ Modelo de Datos Mejorado

**CAMBIOS CRÍTICOS:**

```python
# ❌ ACTUAL: Muy básico
class Business(models.Model):
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True)

# ✅ PROFESIONAL:
class Business(BaseModel):  # BaseModel con UUID, timestamps
    # Identificación
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    
    # Multi-domain support
    primary_domain = models.CharField(max_length=255, unique=True)
    custom_domains = models.JSONField(default=list, blank=True)
    
    # Configuración
    theme = models.ForeignKey('themes.Theme', on_delete=models.PROTECT)
    plan = models.ForeignKey('billing.Plan', on_delete=models.PROTECT)
    
    # Propietario
    owner = models.ForeignKey(User, on_delete=models.PROTECT, related_name='owned_businesses')
    
    # Estado
    status = models.CharField(
        max_length=20,
        choices=[
            ('trial', 'Trial'),
            ('active', 'Active'),
            ('suspended', 'Suspended'),
            ('cancelled', 'Cancelled')
        ]
    )
    
    # Metadata
    settings = models.JSONField(default=dict)  # Configuración flexible
    analytics_enabled = models.BooleanField(default=True)
    
    # Límites
    max_pages = models.IntegerField(default=10)
    max_storage_mb = models.IntegerField(default=500)
    
    class Meta:
        db_table = 'businesses'
        verbose_name = 'Negocio'
        verbose_name_plural = 'Negocios'
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['primary_domain']),
            models.Index(fields=['status']),
        ]
```

---

### 4️⃣ Sistema de Themes/Templates Profesional

**NUEVO MÓDULO CRÍTICO:**

```python
# apps/themes/models.py
class Theme(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    preview_url = models.URLField()
    thumbnail = models.ImageField(upload_to='themes/')
    
    # Configuración
    template_path = models.CharField(max_length=255)  # 'themes/modern_business/'
    css_framework = models.CharField(max_length=50)   # 'tailwind', 'bootstrap'
    
    # Features
    has_blog = models.BooleanField(default=False)
    has_ecommerce = models.BooleanField(default=False)
    has_portfolio = models.BooleanField(default=False)
    
    # Customización
    config_schema = models.JSONField()  # JSON Schema para validar configuración
    
    is_premium = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)


class ThemeCustomization(TenantAwareModel):
    """Personalización del theme por negocio"""
    theme = models.ForeignKey(Theme, on_delete=models.PROTECT)
    config = models.JSONField()  # Colores, fuentes, layout
    custom_css = models.TextField(blank=True)
    custom_js = models.TextField(blank=True)
```

**ESTRUCTURA DE THEMES:**

```
templates/
└── themes/
    ├── modern_business/
    │   ├── base.html
    │   ├── home.html
    │   ├── services.html
    │   ├── contact.html
    │   └── components/
    │       ├── navbar.html
    │       ├── footer.html
    │       └── hero.html
    ├── portfolio_creative/
    ├── restaurant_elegant/
    └── showcase/          # ⚡ TU sitio de demostración
        ├── base.html
        ├── home.html
        ├── pricing.html
        ├── examples.html
        └── contact.html
```

---

### 5️⃣ Routing Multi-Tenant Profesional

```python
# apps/tenants/middleware.py
class TenantMiddleware:
    """
    Detecta el tenant por:
    1. Dominio/subdominio
    2. Path prefix (ej: /business/slug/)
    3. Header (para API)
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Detectar tenant
        tenant = self.get_tenant(request)
        
        if tenant:
            request.tenant = tenant
            request.urlconf = 'config.urls_tenant'  # URLs específicas para tenants
        else:
            request.tenant = None
            request.urlconf = 'config.urls_public'  # URLs para showcase/landing
        
        response = self.get_response(request)
        return response
    
    def get_tenant(self, request):
        # 1. Por dominio
        host = request.get_host().split(':')[0]
        
        # Excluir dominios de la plataforma
        if host in ['mattech.com', 'www.mattech.com', 'localhost']:
            return None
        
        # Buscar por dominio personalizado
        tenant = Business.objects.filter(
            models.Q(primary_domain=host) |
            models.Q(custom_domains__contains=[host])
        ).first()
        
        if tenant:
            return tenant
        
        # 2. Por subdominio
        parts = host.split('.')
        if len(parts) > 2:
            subdomain = parts[0]
            tenant = Business.objects.filter(slug=subdomain).first()
            return tenant
        
        return None
```

**URLs Separadas:**

```python
# config/urls_public.py (tu showcase)
urlpatterns = [
    path('', ShowcaseHomeView.as_view(), name='home'),
    path('pricing/', PricingView.as_view(), name='pricing'),
    path('examples/', ExamplesView.as_view(), name='examples'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
]

# config/urls_tenant.py (sitios de clientes)
urlpatterns = [
    path('', TenantHomeView.as_view(), name='tenant_home'),
    path('servicios/', TenantServicesView.as_view(), name='tenant_services'),
    path('contacto/', TenantContactView.as_view(), name='tenant_contact'),
    path('blog/<slug:slug>/', TenantBlogPostView.as_view(), name='tenant_blog_post'),
]
```

---

### 6️⃣ API-First Approach

**CRÍTICO:** No esperes a "futuro" para API.

```python
# apps/api/v1/urls.py
urlpatterns = [
    # Público (tu showcase)
    path('auth/', include('apps.api.v1.auth.urls')),
    path('pricing/', include('apps.api.v1.pricing.urls')),
    
    # Tenant Management (para clientes que gestionan su sitio)
    path('businesses/<uuid:business_uuid>/', include([
        path('pages/', PageViewSet.as_view({'get': 'list', 'post': 'create'})),
        path('services/', ServiceViewSet.as_view({'get': 'list'})),
        path('media/', MediaLibraryViewSet.as_view({'get': 'list'})),
        path('analytics/', AnalyticsView.as_view()),
    ])),
]
```

**BENEFICIOS:**
- Frontend desacoplado (React/Vue futuro)
- Mobile app posible
- Integraciones con terceros
- Webhooks

---

### 7️⃣ Gestión de Archivos Profesional

```python
# apps/media_library/models.py
class MediaFile(TenantAwareModel):
    uuid = models.UUIDField(default=uuid.uuid4)
    
    # Archivo
    file = models.FileField(upload_to='uploads/%Y/%m/')
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)  # image, video, document
    mime_type = models.CharField(max_length=100)
    size_bytes = models.BigIntegerField()
    
    # Metadata
    title = models.CharField(max_length=255, blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    
    # Organización
    folder = models.ForeignKey('MediaFolder', null=True, blank=True, on_delete=models.SET_NULL)
    tags = models.JSONField(default=list)
    
    # Uso
    used_in_pages = models.ManyToManyField('pages.Page', blank=True)
    
    # Validar límites por tenant
    def clean(self):
        total_size = MediaFile.objects.filter(
            business=self.business
        ).aggregate(total=Sum('size_bytes'))['total'] or 0
        
        if total_size + self.size_bytes > self.business.max_storage_mb * 1024 * 1024:
            raise ValidationError('Límite de almacenamiento excedido')
```

**STORAGE STRATEGY:**

```python
# config/settings/base.py
if ENV == 'production':
    # AWS S3 / CloudFlare R2
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    AWS_STORAGE_BUCKET_NAME = 'mattech-media'
    AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
    
    # Separar por tenant
    AWS_LOCATION = 'media/{tenant_uuid}/'
else:
    # Local development
    MEDIA_ROOT = BASE_DIR / 'media'
    MEDIA_URL = '/media/'
```

---

### 8️⃣ Sistema de Caché Estratégico

```python
# Cache key strategy
CACHE_KEY_PATTERNS = {
    'business': 'business:{slug}',
    'business_by_domain': 'business:domain:{domain}',
    'theme': 'theme:{business_uuid}',
    'page': 'page:{business_uuid}:{slug}',
    'menu': 'menu:{business_uuid}',
}

# services_layer/business_service.py
class BusinessService:
    @staticmethod
    def get_by_domain(domain: str) -> Business:
        cache_key = CACHE_KEY_PATTERNS['business_by_domain'].format(domain=domain)
        
        business = cache.get(cache_key)
        if not business:
            business = Business.objects.filter(
                models.Q(primary_domain=domain) |
                models.Q(custom_domains__contains=[domain])
            ).select_related('theme', 'plan', 'owner').first()
            
            if business:
                cache.set(cache_key, business, timeout=3600)
        
        return business
```

---

### 9️⃣ Testing Desde el Inicio

```
tests/
├── unit/
│   ├── test_models.py
│   ├── test_services.py
│   └── test_utils.py
├── integration/
│   ├── test_tenant_middleware.py
│   ├── test_theme_rendering.py
│   └── test_api.py
├── e2e/
│   └── test_user_flows.py
└── fixtures/
    ├── businesses.json
    └── themes.json
```

```python
# tests/unit/test_services.py
class BusinessServiceTest(TestCase):
    def test_create_business_with_default_theme(self):
        service = BusinessService()
        data = {
            'name': 'Test Business',
            'owner_id': self.user.id,
        }
        business = service.create_business(data)
        
        self.assertIsNotNone(business.theme)
        self.assertEqual(business.status, 'trial')
        self.assertTrue(cache.get(f'business:{business.slug}'))
```

---

### 🔟 CI/CD Desde el Inicio

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
    
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Run tests
        run: |
          pytest --cov=apps --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to production
        run: |
          # Deploy script
```

---

## 🏗️ ARQUITECTURA PROFESIONAL FINAL

### Diagrama de Capas

```
┌─────────────────────────────────────────────────────────────┐
│                      CAPA DE PRESENTACIÓN                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Frontend   │  │   Templates  │  │   API REST   │      │
│  │  (Showcase)  │  │   (Tenants)  │  │     (v1)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CAPA DE APLICACIÓN                        │
│  ┌──────────────────────────────────────────────────┐       │
│  │             Services Layer (Business Logic)       │       │
│  │  • BusinessService                                │       │
│  │  • PageService                                    │       │
│  │  • ThemeService                                   │       │
│  │  • MediaService                                   │       │
│  │  • AnalyticsService                               │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      CAPA DE DOMINIO                         │
│  ┌──────────────────────────────────────────────────┐       │
│  │  Models & Entities (Django ORM)                   │       │
│  │  • Business (Tenant)                              │       │
│  │  • Page, Section, Block                           │       │
│  │  • Theme, ThemeCustomization                      │       │
│  │  • MediaFile, MediaFolder                         │       │
│  │  • User, Permission                               │       │
│  └──────────────────────────────────────────────────┘       │
│  ┌──────────────────────────────────────────────────┐       │
│  │  Domain Services & Validators                     │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   CAPA DE INFRAESTRUCTURA                    │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐              │
│  │ PostgreSQL │ │   Redis    │ │  S3/R2     │              │
│  │  (Primary) │ │  (Cache)   │ │  (Media)   │              │
│  └────────────┘ └────────────┘ └────────────┘              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐              │
│  │   Email    │ │  Logging   │ │ Monitoring │              │
│  │  (SMTP)    │ │ (Sentry)   │ │ (Grafana)  │              │
│  └────────────┘ └────────────┘ └────────────┘              │
└─────────────────────────────────────────────────────────────┘
```

---

### Flujo de Request Multi-Tenant

```
1. Request llega: cliente1.mattech.com/servicios

2. TenantMiddleware:
   ↓
   - Extrae dominio/subdominio
   - Consulta cache: business:domain:cliente1.mattech.com
   - Si no existe en cache → query DB
   - Inyecta request.tenant = Business object
   - Cambia URLconf a urls_tenant.py

3. URL Resolver:
   ↓
   - Usa urls_tenant.py
   - Match: /servicios/ → TenantServicesView

4. View:
   ↓
   - Accede a request.tenant
   - Llama a PageService.get_services_page(business=request.tenant)

5. Service Layer:
   ↓
   - Aplica lógica de negocio
   - Valida permisos
   - Consulta cache
   - Query DB con filtro: business=request.tenant

6. Template Rendering:
   ↓
   - Carga theme del tenant
   - Renderiza con contexto personalizado
   - Aplica custom CSS/JS

7. Response:
   ↓
   - HTML personalizado para cliente1
```

---

### Stack Tecnológico Final

```yaml
Backend:
  Framework: Django 5.0+
  Python: 3.11+
  Database: PostgreSQL 15+
  Cache: Redis 7+
  Task Queue: Celery + Redis (futuro)

Storage:
  Development: Local filesystem
  Production: AWS S3 / Cloudflare R2

Frontend (Showcase):
  Framework: Django Templates + Alpine.js
  CSS: Tailwind CSS
  Build: Vite (optional)

Frontend (Cliente Admin Panel - futuro):
  Framework: Vue 3 / React
  State: Pinia / Zustand
  API: REST → GraphQL (opcional)

DevOps:
  Container: Docker + Docker Compose
  CI/CD: GitHub Actions
  Hosting: 
    - MVP: DigitalOcean / Hetzner VPS
    - Scale: AWS / GCP
  Monitoring: Sentry + Grafana
  Logs: Loguru → CloudWatch

Testing:
  Unit: pytest
  Integration: pytest-django
  E2E: Playwright
  Coverage: >80%

Security:
  HTTPS: Let's Encrypt (Certbot)
  WAF: Cloudflare
  Secrets: .env + Vault (producción)
  CORS: django-cors-headers
  CSRF: Django built-in
```

---

### Estructura de Archivos Final

```
mattech/
├── apps/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py          # BaseModel, TimeStampedModel
│   │   ├── exceptions.py
│   │   └── utils.py
│   │
│   ├── tenants/
│   │   ├── models.py          # Business (Tenant principal)
│   │   ├── middleware.py      # TenantMiddleware
│   │   ├── managers.py        # TenantAwareManager
│   │   ├── mixins.py          # TenantAwareModel
│   │   └── services.py        # TenantService
│   │
│   ├── pages/
│   │   ├── models.py          # Page, Section, Block
│   │   ├── builders.py        # PageBuilder (patrón builder)
│   │   ├── renderers.py       # PageRenderer
│   │   └── validators.py
│   │
│   ├── themes/
│   │   ├── models.py          # Theme, ThemeCustomization
│   │   ├── loader.py          # ThemeLoader
│   │   ├── registry.py        # ThemeRegistry (patrón registro)
│   │   └── templatetags/
│   │       └── theme_tags.py
│   │
│   ├── media_library/
│   │   ├── models.py          # MediaFile, MediaFolder
│   │   ├── storage.py         # CustomStorage
│   │   ├── validators.py      # FileValidator
│   │   └── services.py        # MediaService
│   │
│   ├── forms_builder/
│   │   ├── models.py          # Form, FormField, FormSubmission
│   │   ├── builders.py        # DynamicFormBuilder
│   │   └── validators.py
│   │
│   ├── users/
│   │   ├── models.py          # CustomUser, Role, Permission
│   │   ├── managers.py        # UserManager
│   │   └── services.py        # AuthService
│   │
│   ├── showcase/              # TU sitio web
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── templates/
│   │       └── showcase/
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── auth/
│   │       ├── businesses/
│   │       ├── pages/
│   │       └── serializers/
│   │
│   └── analytics/             # (futuro)
│       ├── models.py          # PageView, Event
│       └── services.py
│
├── config/
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py                # URLs principales
│   ├── urls_public.py         # URLs showcase
│   ├── urls_tenant.py         # URLs clientes
│   ├── wsgi.py
│   └── asgi.py
│
├── services_layer/            # Business Logic pura
│   ├── __init__.py
│   ├── business_service.py
│   ├── page_service.py
│   ├── theme_service.py
│   ├── media_service.py
│   └── analytics_service.py
│
├── domain/                    # Domain-Driven Design concepts
│   ├── events.py              # Domain Events
│   ├── value_objects.py       # Value Objects
│   └── repositories/          # Repository pattern
│       ├── business_repository.py
│       └── page_repository.py
│
├── infrastructure/
│   ├── cache/
│   │   ├── redis_client.py
│   │   └── cache_keys.py
│   ├── storage/
│   │   ├── s3_storage.py
│   │   └── local_storage.py
│   └── email/
│       └── email_service.py
│
├── tests/
│   ├── conftest.py
│   ├── factories/
│   │   ├── business_factory.py
│   │   └── user_factory.py
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── templates/
│   ├── themes/
│   │   ├── modern_business/
│   │   ├── portfolio_creative/
│   │   └── restaurant_elegant/
│   ├── showcase/              # Templates de TU sitio
│   ├── emails/
│   └── admin/
│
├── static/
│   ├── css/
│   ├── js/
│   └── themes/
│       └── modern_business/
│           ├── css/
│           └── js/
│
├── media/                     # Development only
│
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── nginx/
│       └── nginx.conf
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   └── deployment.md
│
├── scripts/
│   ├── setup_dev.sh
│   ├── backup.sh
│   └── deploy.sh
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   ├── production.txt
│   └── testing.txt
│
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── pytest.ini
├── pyproject.toml
├── manage.py
└── README.md
```

---

### Modelo de Datos Completo

```python
# CORE MODELS

class Business(BaseModel):
    """Tenant principal (cada cliente)"""
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    
    # Domains
    primary_domain = models.CharField(max_length=255, unique=True)
    custom_domains = models.JSONField(default=list)
    
    # Relations
    owner = models.ForeignKey('users.User', on_delete=models.PROTECT)
    theme = models.ForeignKey('themes.Theme', on_delete=models.PROTECT)
    plan = models.ForeignKey('billing.Plan', on_delete=models.PROTECT, null=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    is_active = models.BooleanField(default=True)
    
    # Limits
    max_pages = models.IntegerField(default=10)
    max_storage_mb = models.IntegerField(default=500)
    max_users = models.IntegerField(default=3)
    
    # Config
    settings = models.JSONField(default=dict)
    seo_settings = models.JSONField(default=dict)
    
    # Timestamps
    trial_ends_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Page(TenantAwareModel):
    """Página individual dentro de un Business"""
    uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    title = models.CharField(max_length=255)
    slug = models.SlugField()
    
    # Content
    meta_description = models.CharField(max_length=160, blank=True)
    og_image = models.ForeignKey('media_library.MediaFile', null=True, on_delete=models.SET_NULL)
    
    # Structure
    layout = models.CharField(max_length=50)  # 'home', 'services', 'contact'
    sections = models.JSONField(default=list)  # Orden de secciones
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ])
    is_homepage = models.BooleanField(default=False)
    
    # SEO
    seo_title = models.CharField(max_length=70, blank=True)
    seo_keywords = models.JSONField(default=list)
    
    # Versioning (opcional pero recomendado)
    version = models.IntegerField(default=1)
    previous_version = models.ForeignKey('self', null=True, on_delete=models.SET_NULL)
    
    class Meta:
        unique_together = [('business', 'slug')]
        indexes = [
            models.Index(fields=['business', 'status']),
            models.Index(fields=['business', 'is_homepage']),
        ]


class Section(TenantAwareModel):
    """Sección de una página (Hero, Features, Contact Form, etc)"""
    uuid = models.UUIDField(default=uuid.uuid4)
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='page_sections')
    
    section_type = models.CharField(max_length=50)  # 'hero', 'features', 'contact'
    title = models.CharField(max_length=255, blank=True)
    
    # Content (flexible JSON)
    content = models.JSONField(default=dict)
    
    # Layout
    order = models.IntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    
    # Styling
    background_color = models.CharField(max_length=7, blank=True)
    background_image = models.ForeignKey('media_library.MediaFile', null=True, on_delete=models.SET_NULL)
    custom_css_class = models.CharField(max_length=100, blank=True)
    
    class Meta:
        ordering = ['order']


class Theme(models.Model):
    """Template/Theme disponible"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    
    # Preview
    thumbnail = models.ImageField(upload_to='themes/thumbnails/')
    preview_url = models.URLField()
    screenshots = models.JSONField(default=list)
    
    # Technical
    template_directory = models.CharField(max_length=255)
    version = models.CharField(max_length=20)
    author = models.CharField(max_length=100)
    
    # Features
    features = models.JSONField(default=dict)  # {blog: true, ecommerce: false}
    supported_sections = models.JSONField(default=list)  # ['hero', 'features', ...]
    
    # Customization
    config_schema = models.JSONField(default=dict)  # JSON Schema
    default_config = models.JSONField(default=dict)
    
    # Pricing
    is_premium = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    is_active = models.BooleanField(default=True)


class ThemeCustomization(TenantAwareModel):
    """Personalización del theme por Business"""
    theme = models.ForeignKey(Theme, on_delete=models.PROTECT)
    
    # Config
    config = models.JSONField(default=dict)  # {primaryColor: '#xxx', font: '...'}
    
    # Custom Code
    custom_css = models.TextField(blank=True)
    custom_js = models.TextField(blank=True)
    header_code = models.TextField(blank=True)  # Google Analytics, etc.
    
    # Compilado (cache)
    compiled_css = models.TextField(blank=True)
    last_compiled_at = models.DateTimeField(null=True)


class MediaFile(TenantAwareModel):
    """Archivo multimedia subido"""
    uuid = models.UUIDField(default=uuid.uuid4)
    
    # File
    file = models.FileField(upload_to='uploads/%Y/%m/')
    filename = models.CharField(max_length=255)
    original_filename = models.CharField(max_length=255)
    
    # Type
    file_type = models.CharField(max_length=20)  # image, video, document, audio
    mime_type = models.CharField(max_length=100)
    extension = models.CharField(max_length=10)
    
    # Size
    size_bytes = models.BigIntegerField()
    width = models.IntegerField(null=True)  # Para imágenes
    height = models.IntegerField(null=True)
    
    # Metadata
    title = models.CharField(max_length=255, blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    
    # Organization
    folder = models.ForeignKey('MediaFolder', null=True, on_delete=models.SET_NULL)
    tags = models.JSONField(default=list)
    
    # Usage tracking
    used_count = models.IntegerField(default=0)
    
    # Thumbnails (para imágenes)
    thumbnail_sm = models.ImageField(upload_to='uploads/thumbnails/sm/', blank=True)
    thumbnail_md = models.ImageField(upload_to='uploads/thumbnails/md/', blank=True)
    
    uploaded_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class User(AbstractUser):
    """Usuario extendido"""
    uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    
    # Profile
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    
    # Multi-tenant
    businesses = models.ManyToManyField(Business, through='UserBusinessRole')
    current_business = models.ForeignKey(Business, null=True, on_delete=models.SET_NULL, related_name='+')
    
    # Settings
    preferences = models.JSONField(default=dict)
    timezone = models.CharField(max_length=50, default='UTC')
    language = models.CharField(max_length=5, default='es')


class UserBusinessRole(models.Model):
    """Relación Usuario-Negocio con roles"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    
    role = models.CharField(max_length=20, choices=[
        ('owner', 'Owner'),
        ('admin', 'Admin'),
        ('editor', 'Editor'),
        ('viewer', 'Viewer')
    ])
    
    permissions = models.JSONField(default=dict)  # Permisos granulares
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [('user', 'business')]
```

---

### Patrones de Diseño Aplicados

1. **Repository Pattern** → Abstracción de acceso a datos
2. **Service Layer Pattern** → Lógica de negocio centralizada
3. **Builder Pattern** → Construcción de páginas complejas
4. **Strategy Pattern** → Diferentes estrategias de renderizado por theme
5. **Observer Pattern** → Eventos de dominio (ej: BusinessCreated)
6. **Factory Pattern** → Creación de secciones dinámicas
7. **Singleton Pattern** → ThemeRegistry, CacheManager
8. **Template Method Pattern** → BaseView con hooks
9. **Decorator Pattern** → Cache, permisos, logging

---

### Ejemplo Service Layer Completo

```python
# services_layer/business_service.py
from typing import Optional, Dict, Any
from django.db import transaction
from django.core.cache import cache
from apps.tenants.models import Business
from apps.themes.models import Theme
from apps.users.models import User, UserBusinessRole
from domain.events import BusinessCreated
from infrastructure.cache.cache_keys import CacheKeys

class BusinessService:
    """Servicio para gestión de negocios (Tenants)"""
    
    @staticmethod
    @transaction.atomic
    def create_business(
        name: str,
        owner: User,
        theme_slug: str = 'modern_business',
        plan_slug: str = 'free'
    ) -> Business:
        """
        Crea un nuevo negocio con toda su configuración inicial
        
        Aplica:
        - Transacciones
        - Eventos de dominio
        - Configuración por defecto
        - Cache invalidation
        """
        
        # Validaciones
        if Business.objects.filter(owner=owner, status='active').count() >= 5:
            raise ValueError('Límite de negocios alcanzado')
        
        # Obtener theme
        theme = Theme.objects.get(slug=theme_slug, is_active=True)
        
        # Generar slug único
        slug = Business.generate_unique_slug(name)
        
        # Crear Business
        business = Business.objects.create(
            name=name,
            slug=slug,
            primary_domain=f'{slug}.mattech.com',
            owner=owner,
            theme=theme,
            status='trial',
            settings=theme.default_config
        )
        
        # Crear customización de theme
        ThemeCustomization.objects.create(
            business=business,
            theme=theme,
            config=theme.default_config
        )
        
        # Asignar owner como admin
        UserBusinessRole.objects.create(
            user=owner,
            business=business,
            role='owner'
        )
        
        # Crear página home por defecto
        PageService.create_default_homepage(business)
        
        # Emitir evento de dominio
        BusinessCreated.dispatch(business=business, owner=owner)
        
        # Cache
        cache.set(
            CacheKeys.business_by_slug(slug),
            business,
            timeout=3600
        )
        
        return business
    
    @staticmethod
    def get_by_domain(domain: str) -> Optional[Business]:
        """Obtiene business por dominio (con cache)"""
        cache_key = CacheKeys.business_by_domain(domain)
        
        business = cache.get(cache_key)
        if business is None:
            business = Business.objects.filter(
                models.Q(primary_domain=domain) |
                models.Q(custom_domains__contains=[domain]),
                is_active=True
            ).select_related('theme', 'owner').first()
            
            if business:
                cache.set(cache_key, business, timeout=3600)
        
        return business
    
    @staticmethod
    def check_storage_limit(business: Business, file_size_bytes: int) -> bool:
        """Valida si puede subir un archivo"""
        from apps.media_library.models import MediaFile
        
        total = MediaFile.objects.filter(
            business=business
        ).aggregate(total=Sum('size_bytes'))['total'] or 0
        
        limit = business.max_storage_mb * 1024 * 1024
        
        return (total + file_size_bytes) <= limit
```

---

### Estrategia de Despliegue

```yaml
# Fases de Despliegue

MVP (Mes 1-2):
  - 1 VPS (DigitalOcean $12/mo)
  - Docker Compose
  - PostgreSQL + Redis en mismo servidor
  - Archivos en disco local
  - SSL con Let's Encrypt
  - Nginx reverse proxy
  - Hasta 10 clientes

Crecimiento (Mes 3-6):
  - Separar servicios:
    - App server (escalable)
    - DB server (managed PostgreSQL)
    - Redis server (managed)
  - S3/R2 para media files
  - CDN (Cloudflare)
  - Backups automáticos
  - Monitoring (Sentry + Grafana)
  - Hasta 100 clientes

Scale (6+ meses):
  - Load balancer
  - Auto-scaling groups
  - Database replicas (read)
  - Migrar a PostgreSQL Schemas
  - Queue workers (Celery)
  - Full CI/CD
  - 100+ clientes
```

---

## 📋 RESUMEN: CAMBIOS ANTES DE EMPEZAR

### ✅ Añadir Módulos:
- `apps/themes/` - Sistema de plantillas
- `apps/media_library/` - Gestión de archivos
- `apps/showcase/` - TU sitio web de demostración
- `apps/api/` - API REST desde el inicio
- `services_layer/` - Lógica de negocio separada
- `domain/` - Domain events y value objects

### ✅ Mejorar Modelos:
- Business con UUID, status, limits, settings
- Page con versioning y SEO completo
- Section para contenido modular
- MediaFile con metadata y organización
- User con multi-tenant support

### ✅ Infraestructura:
- Middleware multi-tenant robusto
- Sistema de caché con Redis
- Separar URLs (public vs tenant)
- CI/CD con GitHub Actions
- Docker desde el inicio

### ✅ Arquitectura:
- Service Layer Pattern estricto
- Repository Pattern para datos
- Domain Events
- API-First approach
- Testing strategy (>80% coverage)

---

## 🎯 DIFERENCIACIÓN Y FUNCIONALIDADES ÚNICAS POR CLIENTE

### ⚠️ CONCEPTO CRÍTICO

```
┌────────────────────────────────────────────────────────┐
│  Panel Admin (Backend)                                 │
│  → Puede ser IGUAL para todos los clientes            │
│  → Interfaz estándar de gestión                       │
│  → Solo cambia: logo, colores corporativos            │
└────────────────────────────────────────────────────────┘

VS

┌────────────────────────────────────────────────────────┐
│  Sitio Web Público (Frontend para sus clientes)       │
│  → DEBE ser ÚNICO para cada negocio                   │
│  → Funcionalidades específicas por industria          │
│  → Componentes exclusivos según plan/necesidad        │
└────────────────────────────────────────────────────────┘
```

---

### 🧩 SISTEMA DE COMPONENTES MODULARES

Cada negocio puede tener **componentes únicos** que otros no tienen:

```python
# apps/components/models.py

class Component(models.Model):
    """Componente/Feature disponible en la plataforma"""
    
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=50)
    
    # Código del componente
    template_path = models.CharField(max_length=255)
    vue_component_path = models.CharField(max_length=255, blank=True)
    
    # Disponibilidad
    is_premium = models.BooleanField(default=False)
    required_plan = models.CharField(max_length=20)  # basic, pro, enterprise
    
    # Configuración
    config_schema = models.JSONField()  # Qué opciones tiene
    default_config = models.JSONField()
    
    # Dependencias
    requires_components = models.ManyToManyField('self', blank=True)
    
    # Ejemplo de componentes:
    """
    GRATIS/BÁSICOS:
    - contact_form_simple
    - google_maps
    - image_gallery
    - text_section
    - team_members
    
    PREMIUM:
    - booking_system (Reservas)
    - ecommerce_products (Catálogo productos)
    - event_calendar (Calendario eventos)
    - membership_portal (Portal miembros)
    - online_payment (Pagos online)
    - live_chat (Chat en vivo)
    - appointment_scheduler (Agenda citas)
    
    CUSTOM (Por negocio específico):
    - restaurant_menu_digital
    - gym_class_booking
    - real_estate_listings
    - doctor_appointment
    - lawyer_case_tracker
    """


class BusinessComponent(TenantAwareModel):
    """Componentes activos para un negocio específico"""
    
    component = models.ForeignKey(Component, on_delete=models.CASCADE)
    
    # Configuración personalizada
    config = models.JSONField(default=dict)
    custom_code = models.TextField(blank=True)
    
    # Estado
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)  # Orden en el sitio
    
    # Uso
    used_in_pages = models.ManyToManyField('pages.Page', blank=True)
    
    # Metadata
    installed_at = models.DateTimeField(auto_now_add=True)
    configured_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    
    class Meta:
        unique_together = [('business', 'component')]


class CustomFeature(TenantAwareModel):
    """Feature 100% personalizada que SOLO un negocio tiene"""
    
    name = models.CharField(max_length=100)
    slug = models.SlugField()
    description = models.TextField()
    
    # Código personalizado
    template_code = models.TextField()
    css_code = models.TextField(blank=True)
    js_code = models.TextField(blank=True)
    python_code = models.TextField(blank=True)  # ⚠️ Cuidado: riesgo seguridad
    
    # Configuración
    config = models.JSONField(default=dict)
    
    # Integración
    api_endpoints = models.JSONField(default=list)  # APIs externas que usa
    webhooks = models.JSONField(default=list)
    
    # Control
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    
    # Ejemplo:
    """
    Feature: "Sistema de Delivery Propio" 
    - Solo para Restaurante La Guadalupana
    - Integración con su sistema interno
    - Tracking en tiempo real
    - No disponible para otros clientes
    """
```

---

### 🏪 EJEMPLOS REALES DE DIFERENCIACIÓN

#### Caso 1: Restaurante vs Café

```python
# RESTAURANTE "La Guadalupana" (Plan Pro)
components_activos = [
    "hero_video_background",
    "menu_digital_categorizado",      # ⭐ Component premium
    "reservations_system",            # ⭐ Component premium
    "chef_story",
    "instagram_feed",
    "online_ordering",                # ⭐ Component premium
    "event_booking",                  # ⭐ Component premium
]

custom_features = [
    {
        "name": "Calculadora de personas para eventos",
        "description": "Widget único para calcular menú eventos",
        "only_this_business": True
    }
]

# CAFÉ "El Aroma" (Plan Básico)
components_activos = [
    "hero_image_simple",
    "menu_pdf_download",              # ✅ Gratis
    "contact_form_simple",            # ✅ Gratis
    "gallery_basic",                  # ✅ Gratis
    "opening_hours",                  # ✅ Gratis
]

custom_features = []  # No tiene features personalizadas
```

#### Caso 2: Gimnasio vs Estudio Yoga

```python
# GIMNASIO "FitLife" (Plan Enterprise)
components_activos = [
    "class_schedule_interactive",     # ⭐ Premium
    "membership_portal",              # ⭐ Premium + Custom
    "online_class_booking",           # ⭐ Premium
    "trainer_profiles",
    "transformation_gallery",
    "nutrition_calculator",           # ⭐ Custom
    "workout_tracker",                # ⭐ Custom
]

custom_features = [
    {
        "name": "Sistema de check-in con QR",
        "tech": "Integración con su sistema biométrico",
        "only_this_business": True
    },
    {
        "name": "Dashboard de progreso del miembro",
        "description": "Portal exclusivo con métricas",
        "only_this_business": True
    }
]

# ESTUDIO YOGA "Namaste" (Plan Pro)
components_activos = [
    "class_schedule_simple",
    "online_class_booking",           # ⭐ Premium
    "instructor_profiles",
    "meditation_timer",               # ⭐ Widget específico
    "blog_wellness",
]

custom_features = [
    {
        "name": "Biblioteca de videos de clases",
        "description": "Videos on-demand para miembros",
        "only_this_business": True
    }
]
```

#### Caso 3: Tienda Ropa vs Joyería

```python
# TIENDA ROPA "ModaStyle" (Plan Pro + E-commerce)
components_activos = [
    "product_catalog_advanced",       # ⭐ E-commerce
    "shopping_cart",                  # ⭐ E-commerce
    "payment_gateway",                # ⭐ E-commerce
    "size_guide_interactive",         # ⭐ Fashion specific
    "lookbook_gallery",               # ⭐ Fashion specific
    "outfit_builder",                 # ⭐ Custom widget
]

# JOYERÍA "DiamondLux" (Plan Enterprise)
components_activos = [
    "product_catalog_luxury",         # ⭐ Custom template
    "appointment_concierge",          # ⭐ Premium
    "virtual_try_on",                 # ⭐ Custom AR feature
    "custom_design_request",          # ⭐ Form específico
    "certificate_verification",       # ⭐ Custom feature
]

custom_features = [
    {
        "name": "Verificador de autenticidad",
        "description": "Sistema para verificar certificados de diamantes",
        "integration": "API GIA (Gemological Institute)",
        "only_this_business": True
    }
]
```

---

### 📊 MODELO DE NEGOCIO CON COMPONENTES

```python
# Pricing con diferenciación por features

PLANS = {
    "basic": {
        "price": 29,
        "included_components": [
            "contact_form_simple",
            "google_maps",
            "image_gallery_basic",
            "text_sections",
            "social_media_links",
            "opening_hours",
        ],
        "max_pages": 5,
        "custom_code": False,
        "custom_components": 0,
    },
    
    "professional": {
        "price": 79,
        "included_components": [
            # Todos los de Basic +
            "booking_system",
            "event_calendar",
            "newsletter",
            "blog",
            "team_profiles",
            "testimonials_advanced",
            "pricing_tables",
            "faq_system",
        ],
        "max_pages": 20,
        "custom_code": True,          # TÚ puedes agregar CSS/JS
        "custom_components": 2,        # Hasta 2 features exclusivas
    },
    
    "enterprise": {
        "price": 299,
        "included_components": "ALL",  # Todos los disponibles
        "max_pages": -1,               # Ilimitadas
        "custom_code": True,
        "custom_components": -1,       # Ilimitadas features exclusivas
        "custom_theme": True,          # Theme único diseñado para ellos
        "dedicated_support": True,
    }
}

# Add-ons (extras pagados)
ADDONS = {
    "ecommerce": {
        "price": 49,
        "components": [
            "product_catalog",
            "shopping_cart",
            "checkout",
            "payment_gateway",
            "order_management",
            "inventory_tracker",
        ]
    },
    "membership": {
        "price": 39,
        "components": [
            "member_login",
            "member_dashboard",
            "restricted_content",
            "member_directory",
        ]
    },
    "advanced_booking": {
        "price": 29,
        "components": [
            "calendar_advanced",
            "payment_deposits",
            "email_reminders",
            "cancellation_management",
        ]
    }
}
```

---

### 🔧 IMPLEMENTACIÓN TÉCNICA

#### 1. Registry Pattern para Componentes

```python
# apps/components/registry.py

class ComponentRegistry:
    """Registro central de todos los componentes disponibles"""
    
    _components = {}
    
    @classmethod
    def register(cls, slug: str):
        """Decorator para registrar componentes"""
        def decorator(component_class):
            cls._components[slug] = component_class
            return component_class
        return decorator
    
    @classmethod
    def get(cls, slug: str):
        return cls._components.get(slug)
    
    @classmethod
    def get_for_business(cls, business: Business) -> list:
        """Obtiene solo componentes disponibles para este negocio"""
        available = []
        
        # Componentes del plan
        plan_components = business.plan.included_components
        
        # Componentes adicionales activados
        active_components = BusinessComponent.objects.filter(
            business=business,
            is_active=True
        ).select_related('component')
        
        for bc in active_components:
            component_class = cls.get(bc.component.slug)
            if component_class:
                available.append({
                    'slug': bc.component.slug,
                    'class': component_class,
                    'config': bc.config
                })
        
        return available


# Uso:

@ComponentRegistry.register('booking_system')
class BookingSystemComponent:
    template = 'components/booking/booking_system.html'
    
    def render(self, config: dict, context: dict):
        # Renderizar el componente
        pass
    
    def get_data(self, business: Business):
        # Obtener datos específicos
        pass


@ComponentRegistry.register('restaurant_menu_digital')
class RestaurantMenuComponent:
    template = 'components/restaurant/digital_menu.html'
    
    # Este componente es específico para restaurantes
    required_plan = 'professional'
    category = 'restaurant'
    
    def render(self, config: dict, context: dict):
        # Renderizar menú digital con categorías, precios, etc.
        pass
```

#### 2. Template Rendering Dinámico

```html
<!-- templates/themes/base/page.html -->

{% load component_tags %}

<div class="page-content">
    {% for section in page.sections.all %}
        
        {% if section.component %}
            {# Componente estándar del sistema #}
            {% render_component section.component business=request.tenant config=section.config %}
        
        {% elif section.custom_feature %}
            {# Feature personalizada única #}
            {% render_custom_feature section.custom_feature business=request.tenant %}
        
        {% else %}
            {# Sección estática #}
            {% include section.template_path with content=section.content %}
        {% endif %}
        
    {% endfor %}
</div>
```

#### 3. Custom Templatetag para Componentes

```python
# apps/components/templatetags/component_tags.py

from django import template
from apps.components.registry import ComponentRegistry

register = template.Library()

@register.simple_tag(takes_context=True)
def render_component(context, component_slug, business, config):
    """Renderiza un componente dinámicamente"""
    
    # Verificar que el negocio tiene acceso a este componente
    has_access = BusinessComponent.objects.filter(
        business=business,
        component__slug=component_slug,
        is_active=True
    ).exists()
    
    if not has_access:
        return ''  # O mensaje de upgrade
    
    # Obtener el componente del registry
    component_class = ComponentRegistry.get(component_slug)
    
    if not component_class:
        return f'<!-- Component {component_slug} not found -->'
    
    # Renderizar
    component = component_class()
    return component.render(config, context)


@register.simple_tag
def has_component(business, component_slug):
    """Verifica si un negocio tiene un componente"""
    return BusinessComponent.objects.filter(
        business=business,
        component__slug=component_slug,
        is_active=True
    ).exists()
```

#### 4. Admin Interface para Activar/Desactivar

```python
# apps/components/admin.py

class BusinessComponentInline(admin.TabularInline):
    model = BusinessComponent
    extra = 0
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Mostrar solo componentes disponibles según el plan
        business = self.parent_obj
        return qs.filter(
            component__required_plan__in=business.get_allowed_plans()
        )


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    inlines = [BusinessComponentInline]
    
    fieldsets = (
        ('Info Básica', {...}),
        ('Plan y Features', {
            'fields': ('plan', 'custom_features_enabled')
        }),
    )
```

---

### 🎨 INTERFAZ DE USUARIO PARA AGREGAR COMPONENTES

```python
# Vista en el panel admin del cliente

┌──────────────────────────────────────────────────┐
│  Componentes Disponibles                         │
├──────────────────────────────────────────────────┤
│                                                  │
│  ✅ ACTIVOS EN TU SITIO                          │
│  ┌────────────────────────────────────────┐     │
│  │ 📋 Formulario de Contacto              │     │
│  │ 🗺️  Google Maps                         │     │
│  │ 📸 Galería de Imágenes                  │     │
│  │ 📅 Calendario de Eventos    [Premium]   │     │
│  └────────────────────────────────────────┘     │
│                                                  │
│  🔒 DISPONIBLES EN TU PLAN                       │
│  ┌────────────────────────────────────────┐     │
│  │ 🎫 Sistema de Reservas     [Activar]    │     │
│  │ 🛒 Catálogo de Productos   [Activar]    │     │
│  │ 💳 Pagos Online            [Activar]    │     │
│  └────────────────────────────────────────┘     │
│                                                  │
│  ⭐ REQUIEREN UPGRADE                            │
│  ┌────────────────────────────────────────┐     │
│  │ 👥 Portal de Miembros                   │     │
│  │ 📊 Dashboard Analytics                  │     │
│  │    Disponible en Plan Pro               │     │
│  │    [Upgrade Plan →]                     │     │
│  └────────────────────────────────────────┘     │
│                                                  │
│  🔧 CUSTOM FEATURES (Solo tú)                    │
│  ┌────────────────────────────────────────┐     │
│  │ ⚙️  Sistema de Tracking de Pedidos      │     │
│  │    Creado específicamente para ti       │     │
│  │    Contacta soporte para modificaciones │     │
│  └────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

---

### ✅ RESUMEN FINAL

#### SÍ PUEDES:

1. ✅ **Agregar componentes únicos** que solo UN negocio tiene
2. ✅ **Crear features completamente personalizadas** (código único)
3. ✅ **Vender la misma plantilla base** con funcionalidades diferentes
4. ✅ **Cobrar extra por componentes premium** (upselling)
5. ✅ **Tener planes con diferentes features incluidos**
6. ✅ **Desarrollo custom para clientes Enterprise**
7. ✅ **Reutilizar componentes** en múltiples negocios si quieres

#### ARQUITECTURA:

```
Base Framework (Django Multi-tenant)
    ↓
Theme System (Visual/Layout)
    ↓
Component Registry (Features modulares)
    ↓
Business Components (Features activas por negocio)
    ↓
Custom Features (Código único por negocio)
    ↓
Resultado: Cada sitio es ÚNICO aunque use la misma base
```

#### DIFERENCIA CLAVE:

```
Panel Admin Backend:
→ Interfaz estándar para todos ✅
→ Solo personalización cosmética (logo/colores)

Sitio Web Frontend:
→ Completamente diferente entre negocios ✅
→ Componentes únicos por cliente
→ Código personalizado por cliente
→ Funcionalidades exclusivas
```

---

## 🚀 PRÓXIMOS PASOS RECOMENDADOS

1. **Configurar entorno base**
   - Crear virtualenv
   - Instalar Django + PostgreSQL
   - Setup Docker Compose

2. **Estructura inicial**
   - Crear apps/ según arquitectura
   - Configurar settings multi-ambiente
   - Setup pre-commit hooks

3. **Desarrollar core multi-tenant**
   - Modelo Business
   - TenantMiddleware
   - Sistema de cache

4. **Sistema de componentes modulares**
   - Component Registry
   - BusinessComponent model
   - Template tags dinámicos

5. **Crear primer theme + componentes básicos**
   - Theme "Modern Business"
   - 10 componentes esenciales gratis
   - 5 componentes premium

6. **Tu sitio showcase**
   - Landing page
   - Pricing (con features por plan)
   - Examples
   - Signup flow

¿Quieres que empecemos con el **paso 1** y configure todo el proyecto Django profesional desde cero?