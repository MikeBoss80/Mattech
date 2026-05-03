# 🎉 MatTech Platform - Setup Completo

## ✅ Lo que se ha creado:

### 📂 Estructura del Proyecto

```
MatTech/
├── apps/                       # ✅ Todas las aplicaciones Django
│   ├── core/                   # ✅ Modelos base, utilidades
│   ├── tenants/                # ✅ Sistema multi-tenant
│   ├── business/               # ✅ Modelo Business (tenant principal)
│   ├── users/                  # ✅ Modelo User personalizado
│   ├── themes/                 # ✅ Sistema de themes
│   ├── components/             # ✅ Componentes modulares
│   ├── pages/                  # ✅ Gestión de páginas
│   ├── media_library/          # ✅ Biblioteca de medios
│   ├── forms_builder/          # ✅ Constructor de formularios
│   ├── showcase/               # ✅ Sitio web de MatTech
│   └── api/                    # ✅ API REST (estructura)
│
├── config/                     # ✅ Configuración Django
│   ├── settings/
│   │   ├── base.py            # ✅ Settings base
│   │   ├── development.py     # ✅ Settings desarrollo
│   │   ├── production.py      # ✅ Settings producción
│   │   └── testing.py         # ✅ Settings tests
│   ├── urls.py                # ✅ URLs principales
│   ├── urls_public.py         # ✅ URLs showcase
│   ├── urls_tenant.py         # ✅ URLs tenants
│   ├── wsgi.py                # ✅ WSGI
│   └── asgi.py                # ✅ ASGI
│
├── templates/                  # ✅ Templates HTML
│   ├── showcase/              # ✅ Templates showcase
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── pricing.html
│   │   ├── examples.html
│   │   └── features.html
│   └── themes/                # Directorio para themes
│       └── modern_business/
│
├── requirements/              # ✅ Dependencias Python
│   ├── base.txt
│   ├── development.txt
│   ├── production.txt
│
├── docker/                    # Docker files
├── static/                    # ✅ Archivos estáticos
├── media/                     # ✅ Uploads (dev)
├── logs/                      # ✅ Logs
│
├── Dockerfile                 # ✅ Docker image
├── docker-compose.yml         # ✅ Docker compose (dev)
├── docker-compose.prod.yml    # ✅ Docker compose (prod)
├── .env                       # ✅ Variables de entorno
├── .env.example               # ✅ Ejemplo de .env
├── .gitignore                 # ✅ Git ignore
├── manage.py                  # ✅ Django manage
├── pytest.ini                 # ✅ Pytest config
├── pyproject.toml             # ✅ Python project config
├── .pre-commit-config.yaml    # ✅ Pre-commit hooks
├── setup.ps1                  # ✅ Script de setup
├── README.MD                  # ✅ Plan de negocio original
├── README_PROJECT.md          # ✅ Documentación técnica
└── README_QUICK.md            # ✅ Quick start guide
```

---

## 🚀 PASOS PARA INICIAR EL PROYECTO

### Opción 1: Setup Automático (Recomendado)

```powershell
# Ejecutar script de setup
.\setup.ps1

# El script creará:
# - Virtual environment
# - Instalará dependencias
# - Creará .env
# - Creará directorios necesarios
```

### Opción 2: Setup Manual

#### 1. Crear Base de Datos PostgreSQL

```powershell
# Opción A: Usar Laragon (si tienes PostgreSQL instalado)
# - Abre Laragon
# - Inicia PostgreSQL
# - Crea base de datos 'mattech_db'

# Opción B: Usar psql
psql -U postgres
CREATE DATABASE mattech_db;
CREATE USER mattech_user WITH PASSWORD 'password123';
GRANT ALL PRIVILEGES ON DATABASE mattech_db TO mattech_user;
\q
```

#### 2. Configurar Virtual Environment

```powershell
# Crear virtual environment
python -m venv venv

# Activar
.\venv\Scripts\Activate.ps1

# Actualizar pip
python -m pip install --upgrade pip
```

#### 3. Instalar Dependencias

```powershell
# Instalar dependencias de desarrollo
pip install -r requirements/development.txt
```

#### 4. Configurar Variables de Entorno

El archivo `.env` ya está creado. Edítalo si necesitas cambiar:

```env
# Database
DB_NAME=mattech_db
DB_USER=postgres
DB_PASSWORD=postgres  # ← Cambia esto
DB_HOST=localhost
DB_PORT=5432
```

#### 5. Ejecutar Migraciones

```powershell
# Crear tablas en la base de datos
python manage.py migrate
```

#### 6. Crear Superusuario

```powershell
# Crear usuario admin
python manage.py createsuperuser

# Sigue las instrucciones:
# - Username: admin
# - Email: admin@mattech.com
# - Password: (elige una contraseña segura)
```

#### 7. Iniciar Servidor de Desarrollo

```powershell
python manage.py runserver
```

#### 8. Acceder a la Aplicación

- **Sitio Showcase**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API Docs**: http://localhost:8000/api/docs/

---

## 🎯 PRÓXIMOS PASOS: Crear tu Primer Theme y Business

### 1. Crear un Theme por defecto (en el Admin)

```
1. Ve a http://localhost:8000/admin/
2. Themes → Add Theme
3. Completa:
   - Name: Modern Business
   - Slug: modern_business
   - Template Directory: themes/modern_business/
   - Is Active: ✓
   - Save
```

### 2. Crear tu Primer Business (Python Shell)

```powershell
python manage.py shell
```

```python
from apps.users.models import User
from apps.themes.models import Theme
from apps.business.models import Business

# Get superuser
user = User.objects.first()

# Get theme
theme = Theme.objects.get(slug='modern_business')

# Create business
business = Business.objects.create(
    name="Mi Primer Negocio",
    slug="negocio1",
    owner=user,
    theme=theme,
    plan='professional',
    status='active'
)

print(f"✅ Business creado: {business.name}")
print(f"🌐 URL: {business.get_absolute_url()}")
print(f"📍 Domain: {business.primary_domain}")
```

### 3. Crear Primera Página

```python
from apps.pages.models import Page

page = Page.objects.create(
    business=business,
    title="Home",
    slug="",  # Empty slug for homepage
    is_homepage=True,
    status='published',
    published_by=user
)

print(f"✅ Página creada: {page.title}")
```

### 4. Acceder al Sitio del Tenant

Por defecto, el dominio será: `negocio1.mattech.com`

Para testing local, puedes:

**Opción A: Editar hosts file**
```
# C:\Windows\System32\drivers\etc\hosts
127.0.0.1 negocio1.mattech.test
```

Luego visita: `http://negocio1.mattech.test:8000`

**Opción B: Usar Header**
```python
# Headers en request
X-Tenant-Slug: negocio1
```

---

## 📊 Verificar que Todo Funciona

```powershell
# Test 1: Verificar migraciones
python manage.py showmigrations

# Test 2: Verificar apps instaladas
python manage.py check

# Test 3: Correr tests (cuando los crees)
pytest

# Test 4: Shell interactivo
python manage.py shell_plus  # (requiere django-extensions)
```

---

## 🐳 Opción Alternativa: Usar Docker

```powershell
# Iniciar todos los servicios (PostgreSQL, Redis, Django)
docker-compose up --build

# En otra terminal, ejecutar migraciones
docker-compose exec web python manage.py migrate

# Crear superuser
docker-compose exec web python manage.py createsuperuser

# Ver logs
docker-compose logs -f web

# Detener servicios
docker-compose down
```

---

## 🛠️ Comandos Útiles Django

```powershell
# Crear nueva app
python manage.py startapp nombre_app

# Crear migraciones
python manage.py makemigrations

# Ver SQL de migraciones
python manage.py sqlmigrate app_name 0001

# Shell de Django
python manage.py shell

# Shell mejorado (con django-extensions)
python manage.py shell_plus

# Crear datos de prueba
python manage.py loaddata fixtures/initial_data.json

# Colectar archivos estáticos
python manage.py collectstatic

# Limpiar cache
python manage.py clear_cache  # (comando custom por crear)
```

---

## 📦 Dependencias Instaladas

### Core
- Django 5.0
- PostgreSQL (psycopg2-binary)
- Redis (django-redis)

### API
- Django REST Framework
- drf-spectacular (API docs)

### Utils
- Pillow (imágenes)
- python-slugify
- python-decouple

### Development
- django-debug-toolbar
- django-extensions
- ipython

### Testing
- pytest
- pytest-django
- factory-boy

---

## 🔐 Seguridad

- ✅ CSRF protection habilitado
- ✅ Secret key configurada
- ✅ Passwords hasheados
- ✅ SQL injection protection (ORM)
- ✅ XSS protection
- ⚠️ **IMPORTANTE**: Cambiar SECRET_KEY en producción

---

## 📝 Notas Importantes

1. **PostgreSQL debe estar corriendo** antes de ejecutar migraciones
2. **Redis** es opcional para desarrollo (se usa para caché)
3. Los **archivos media** en desarrollo se guardan en `media/`
4. En **producción** deberás usar S3/R2 para media files (ya configurado)
5. El archivo `.env` NO debe commitearse a Git (ya está en .gitignore)

---

## ❓ ¿Problemas?

### Error: "No module named 'apps'"
```powershell
# Asegúrate de que el virtual environment esté activado
.\venv\Scripts\Activate.ps1
```

### Error: "FATAL: database does not exist"
```powershell
# Crea la base de datos en PostgreSQL
createdb mattech_db
```

### Error: "Port 8000 already in use"
```powershell
# Usar otro puerto
python manage.py runserver 8001
```

### Error al importar environ
```powershell
# Reinstalar django-environ
pip install django-environ
```

---

## ✅ CHECKLIST INICIAL

- [ ] PostgreSQL instalado y corriendo
- [ ] Base de datos `mattech_db` creada
- [ ] Virtual environment creado y activado
- [ ] Dependencias instaladas
- [ ] Archivo `.env` configurado
- [ ] Migraciones ejecutadas
- [ ] Superusuario creado
- [ ] Servidor de desarrollo corriendo
- [ ] Admin panel accesible
- [ ] Showcase site funcional

---

## 🎓 Recursos para Aprender

- **Django Docs**: https://docs.djangoproject.com/
- **DRF Docs**: https://www.django-rest-framework.org/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/
- **Tailwind CSS**: https://tailwindcss.com/docs

---

## 🚀 ¡Estás Listo!

Tu plataforma MatTech está completamente configurada y lista para desarrollo.

**Siguiente objetivo recomendado:**
1. Crear templates para el theme `modern_business`
2. Implementar componentes básicos (hero, features, contact)
3. Crear tu primer sitio de cliente real
4. Desarrollar el panel de administración para clientes

---

**¿Necesitas ayuda?** Consulta `README_PROJECT.md` para documentación técnica completa.

**¡Éxito con tu proyecto MatTech! 🎉**
