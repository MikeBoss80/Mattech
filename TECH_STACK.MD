# TECH STACK - MatTech Platform

## 1. Objetivo del documento

Definir el stack tecnologico oficial de MatTech, separando:

- Estado actual (lo que ya existe en el proyecto)
- Stack recomendado (para evolucionar el MVP a SaaS escalable)
- Guia de aplicacion por fases

Este documento se alinea con PRD y DESIGN para mantener coherencia entre negocio, arquitectura y experiencia de usuario.

---

## 2. Stack actual verificado (as-is)

### 2.1 Backend

- Lenguaje: Python 3.11
- Framework: Django 5.x
- API: Django REST Framework + django-filter
- Multi-tenant: implementacion propia por dominio/business mediante middleware
- Configuracion por entorno: `config/settings/base.py`, `development.py`, `production.py`, `testing.py`

### 2.2 Base de datos y cache

- DB principal: PostgreSQL 15 (Docker)
- Driver DB: `psycopg2-binary`
- Cache:
  - Desarrollo/base: LocMemCache
  - Produccion: Redis (via `django-redis`)

### 2.3 Frontend

- Renderizado principal: Django Templates (SSR)
- Estilos: Tailwind CSS 3.4 + PostCSS + Autoprefixer
- Plugins Tailwind: forms, typography, aspect-ratio
- JS: Vanilla JS en `static/js`

### 2.4 Infraestructura

- Contenedores: Docker + Docker Compose
- Servicios de runtime:
  - `web` (Django/Gunicorn)
  - `db` (PostgreSQL)
  - `redis` (cache/sesiones)
  - `nginx` (reverse proxy en prod)
- Servidor WSGI: Gunicorn
- Static/media:
  - Local: WhiteNoise + volumenes Docker
  - Opcional futuro: S3/R2 (ya contemplado en settings)

### 2.5 Calidad y testing

- Formato/lint: Black + isort + Flake8 + Pylint
- Testing: pytest + pytest-django + cobertura en `apps`
- Configuracion de pruebas dedicada: `config.settings.testing`

### 2.6 Observabilidad y seguridad

- Logs: consola + archivo rotativo
- Error tracking: Sentry (opcional, por DSN)
- Seguridad Django:
  - CSRF
  - Cookies seguras en prod
  - HSTS en prod
  - `ALLOWED_HOSTS` y CORS por entorno

---

## 3. Stack recomendado (to-be)

### 3.1 Principio rector

Mantener **monolito modular Django multi-tenant** en MVP y crecimiento temprano. Es la opcion mas eficiente para velocidad de entrega, costo y mantenibilidad.

### 3.2 Backend recomendado

- Django como nucleo de dominio y panel admin
- DRF para APIs de integracion y futura app SPA
- Capa de servicios por modulo para aislar logica de negocio
- Celery + Redis para tareas asincronas (emails, notificaciones, jobs)

### 3.3 Datos y persistencia recomendados

- PostgreSQL como DB unica principal
- Redis para cache y colas
- Almacenamiento de archivos:
  - Fase inicial: local/volumen
  - Fase productiva: S3 o Cloudflare R2

### 3.4 Frontend recomendado

- Corto plazo: Django Templates + Tailwind (actual)
- Mediano plazo:
  - Mantener landing y paginas marketing en SSR
  - Exponer APIs para dashboard/portal
- Largo plazo (solo si hay necesidad real): React para panel avanzado

### 3.5 DevOps recomendado

- Docker Compose para local y servidores pequenos
- Nginx + Gunicorn para produccion inicial
- CI basica (GitHub Actions o GitLab CI):
  - Lint
  - Tests
  - Build CSS
  - Deploy controlado

### 3.6 Seguridad recomendada

- Gestion de secretos solo por variables de entorno
- Forzar HTTPS extremo a extremo
- Politicas CSP y rate limiting en endpoints sensibles
- Auditoria de permisos por tenant y por rol

---

## 4. Versionado recomendado del stack

- Python: 3.11 (actual) -> evaluar 3.12 en ventana de mantenimiento
- Django: 5.x LTS/estable
- PostgreSQL: 15+
- Redis: 7+
- Node.js (tooling frontend): 20 LTS
- Tailwind: 3.4.x (actual) -> evaluar 4.x cuando el proyecto lo requiera

---

## 5. Decision de arquitectura frontend

Decision recomendada para 2026: **hibrido SSR + API-first progresivo**

- SSR (Django Templates) para:
  - landing
  - sitio publico por tenant
  - secciones SEO
- API (DRF) para:
  - formularios
  - integraciones
  - paneles con interaccion avanzada

Evitar migrar todo a SPA de forma temprana reduce complejidad y acelera time-to-market.

---

## 6. Brechas detectadas y recomendaciones de aplicacion

### 6.1 Brechas actuales

- Redis esta definido en Docker y prod, pero base usa LocMem por defecto.
- Celery aun no esta integrado para trabajos asincronos.
- CI/CD no esta estandarizado en repositorio.
- Algunas dependencias estan marcadas como opcionales y conviene oficializarlas por fase.
- Testing esta preparado, pero falta establecer umbral de cobertura minimo por modulo.

### 6.2 Recomendaciones concretas (ordenadas)

1. Estandarizar entorno Python y Node por archivo (`.python-version` o documentacion fija + `.nvmrc`).
2. Consolidar cache/sesiones en Redis en todos los entornos no-test.
3. Definir checklist de release: lint + test + collectstatic + migraciones.
4. Crear pipeline CI minima para PRs (lint + pytest + build Tailwind).
5. Incorporar Celery para tareas de contacto/notificaciones.
6. Definir politicas de seguridad: CSP, rate-limit y hardening de cookies.
7. Formalizar observabilidad: Sentry activo + logs estructurados + health checks.

---

## 7. Plan de adopcion por fases

### Fase 1 - Estabilizacion MVP (1-2 semanas)

- Unificar variables de entorno dev/prod
- Activar Redis de forma consistente
- Congelar versiones criticas
- Definir DoD tecnico para cada modulo

### Fase 2 - Calidad y despliegue (2-3 semanas)

- Pipeline CI en PR
- Cobertura minima objetivo (ej. >=70% en apps core/tenants/business)
- Health endpoint + checks operativos
- Checklist de deploy documentada

### Fase 3 - Escalabilidad funcional (3-5 semanas)

- Celery + Redis queue
- Almacenamiento cloud para media
- API contracts versionados para integraciones

---

## 8. Criterios para aceptar este stack

El stack queda validado si cumple:

- Time to first page < 3s en tenant publico
- Aislamiento de datos multi-tenant garantizado
- Deploy reproducible por Docker
- Build y tests automatizados en PR
- Observabilidad minima activa en produccion

---

## 9. Resumen ejecutivo

MatTech ya tiene una base tecnica correcta para un SaaS multi-tenant: Django + PostgreSQL + Redis + Tailwind + Docker.

La recomendacion es evolucionar con enfoque incremental:

- consolidar operaciones (CI, seguridad, observabilidad)
- agregar asincronia (Celery)
- mantener frontend hibrido hasta que la complejidad del producto justifique una SPA completa.
