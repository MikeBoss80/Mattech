# 📦 Instalación de Dependencias - MatTech

## 🚀 Instalación Rápida (Recomendado)

### Opción 1: Script Automático

```powershell
# Ejecutar el script de instalación
.\install.ps1
```

### Opción 2: Manual

```powershell
# 1. Actualizar pip
python -m pip install --upgrade pip

# 2. Instalar dependencias esenciales
pip install -r requirements/essential.txt

# 3. Verificar
python manage.py check
```

---

## 📋 Instalación Paso a Paso

### 1️⃣ Verificar Python

```powershell
python --version
# Debe ser Python 3.10 o superior
```

### 2️⃣ Activar Entorno Virtual

```powershell
# Si no existe, créalo
python -m venv venv

# Activar (Windows)
venv\Scripts\activate
```

### 3️⃣ Actualizar Pip

```powershell
python -m pip install --upgrade pip
```

### 4️⃣ Instalar Dependencias

**Opción A: Solo lo esencial (recomendado para empezar)**
```powershell
pip install -r requirements/essential.txt
```

**Opción B: Todas las dependencias base**
```powershell
pip install -r requirements/base.txt
```

**Opción C: Con herramientas de desarrollo**
```powershell
pip install -r requirements/development.txt
```

### 5️⃣ Crear Archivo .env

```powershell
# Copiar el ejemplo
copy .env.example .env
```

**Configuración mínima en .env:**

```env
DEBUG=True
SECRET_KEY=django-insecure-change-this-in-production-12345678
ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_SETTINGS_MODULE=config.settings.development

# Database (PostgreSQL)
DB_ENGINE=django.db.backends.postgresql
DB_NAME=mattech_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0
```

### 6️⃣ Verificar Instalación

```powershell
# Verificar Django
python -c "import django; print(django.get_version())"

# Verificar configuración
python manage.py check
```

### 7️⃣ Correr el Servidor

```powershell
python manage.py runserver
```

---

## ⚠️ Problemas Comunes y Soluciones

### Error: ModuleNotFoundError: No module named 'django'

**Causa:** Django no está instalado en el entorno virtual.

**Solución:**
```powershell
# Asegúrate de que el venv esté activado (debe aparecer (venv) al inicio)
venv\Scripts\activate

# Instala Django y dependencias esenciales
pip install -r requirements/essential.txt
```

### Error: "Getting requirements to build wheel" con KeyError

**Causa:** Versiones incompatibles de paquetes o pip desactualizado.

**Solución:**
```powershell
# Actualizar pip primero
python -m pip install --upgrade pip

# Instalar solo lo esencial
pip install -r requirements/essential.txt

# Si sigue fallando, instalar paquetes uno por uno:
pip install Django
pip install django-environ
pip install djangorestframework
```

### Error: ModuleNotFoundError: No module named 'environ'

**Solución:**
```powershell
pip install django-environ
```

### Error: No module named 'apps' o ImportError con constants

**Causa:** Imports circulares o ejecutar desde directorio incorrecto.

**Solución:**
```powershell
# Asegúrate de estar en la raíz del proyecto
cd C:\laragon\www\MatTech

# Verifica que los archivos existan
dir apps\core\constants.py
dir apps\core\storage_utils.py
dir apps\core\url_utils.py

# Ejecuta desde la raíz
python manage.py check
```

### Error: Can't connect to database

**Causa:** PostgreSQL no está corriendo o configuración incorrecta.

**Solución:**
```powershell
# Verifica que PostgreSQL esté corriendo
# O usa SQLite para desarrollo rápido

# Edita .env y cambia a SQLite temporalmente:
# DB_ENGINE=django.db.backends.sqlite3
# DB_NAME=db.sqlite3
```

---

## 📦 Archivos de Requirements

El proyecto tiene 3 archivos de requirements:

1. **`requirements/essential.txt`** ⭐ (Recomendado para empezar)
   - Solo lo esencial para que funcione
   - Django, DRF, base de datos, cache
   
2. **`requirements/base.txt`**
   - Dependencias completas para producción
   - Incluye monitoreo, storage, etc.
   
3. **`requirements/development.txt`**
   - Herramientas de desarrollo
   - Debugging, testing, linting

**Instalación recomendada:**
```powershell
# Para comenzar rápido
pip install -r requirements/essential.txt

# Cuando todo funcione, agregar el resto
pip install -r requirements/development.txt
```

---

## 📋 Dependencias Instaladas

### Esenciales (essential.txt)
- **Django >=5.0** - Framework principal
- **django-environ** - Variables de entorno
- **djangorestframework** - API REST
- **psycopg2-binary** - PostgreSQL
- **redis & django-redis** - Cache
- **Pillow** - Procesamiento de imágenes
- **whitenoise** - Archivos estáticos

### Adicionales (base.txt)
- **drf-spectacular** - Documentación API
- **sentry-sdk** - Monitoreo de errores

### Desarrollo (development.txt)
- **django-debug-toolbar** - Debugging
- **django-extensions** - Comandos útiles
- **black, flake8, isort** - Code quality

---

## 🔍 Comandos Útiles

```powershell
# Ver paquetes instalados
pip list

# Ver información del proyecto
python manage.py check --deploy

# Ver todas las settings
python manage.py diffsettings

# Shell interactivo de Django
python manage.py shell

# Ver migraciones pendientes
python manage.py showmigrations
```

---

## 🚀 Inicio Rápido Completo

```powershell
# 1. Actualizar pip
python -m pip install --upgrade pip

# 2. Instalar dependencias
pip install -r requirements/essential.txt

# 3. Copiar configuración
copy .env.example .env

# 4. Editar .env con tu configuración (opcional usar SQLite para pruebas)

# 5. Verificar
python manage.py check

# 6. Migrar base de datos
python manage.py migrate

# 7. Crear superusuario
python manage.py createsuperuser

# 8. Correr servidor
python manage.py runserver

# 9. Abrir en navegador
# http://localhost:8000 (aplicación)
# http://localhost:8000/admin (panel admin)
```

---

## 💾 Base de Datos Rápida con SQLite

Si no tienes PostgreSQL instalado, usa SQLite para empezar:

**Edita tu .env:**
```env
DEBUG=True
SECRET_KEY=django-insecure-change-this-12345678
ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_SETTINGS_MODULE=config.settings.development

# SQLite (más fácil para empezar)
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=

# Redis (puedes deshabilitarlo temporalmente)
REDIS_URL=redis://localhost:6379/0
```

Luego:
```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

**¡Listo para comenzar! 🚀**
