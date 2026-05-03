"""
Development Settings
"""
from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '*.localhost', '.mattech.test']

# Development apps (solo si están instalados)
DEVELOPMENT_APPS = []

try:
    import debug_toolbar
    DEVELOPMENT_APPS.append('debug_toolbar')
except ImportError:
    pass

try:
    import django_extensions
    DEVELOPMENT_APPS.append('django_extensions')
except ImportError:
    pass

INSTALLED_APPS += DEVELOPMENT_APPS

# Debug Toolbar (solo si está instalado)
if 'debug_toolbar' in INSTALLED_APPS:
    MIDDLEWARE += [
        'debug_toolbar.middleware.DebugToolbarMiddleware',
    ]
    INTERNAL_IPS = [
        '127.0.0.1',
        'localhost',
    ]

# Django Extensions (solo si está instalado)
if 'django_extensions' in INSTALLED_APPS:
    SHELL_PLUS_PRINT_SQL = True

# Email to console
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Disable caching in development (opcional)
# CACHES = {
#     'default': {
#         'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
#     }
# }

# REST Framework - enable browsable API in dev
REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'] = [
    'rest_framework.renderers.JSONRenderer',
    'rest_framework.renderers.BrowsableAPIRenderer',
]

# Logging - more verbose in development
LOGGING['root']['level'] = 'DEBUG'
LOGGING['loggers']['apps']['level'] = 'DEBUG'

# Allow all CORS in development
CORS_ALLOW_ALL_ORIGINS = True

# File uploads - local storage
USE_S3 = False
USE_R2 = False
