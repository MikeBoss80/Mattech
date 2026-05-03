"""
Production Settings
"""
from .base import *
from django.core.exceptions import ImproperlyConfigured

#aseguramos de que la SECRET_KEY esté configurada en producción
# Esto es crucial para la seguridad de la aplicación. Si no se establece, lanzamos una excepción para evitar que la aplicación se ejecute con una configuración insegura.
#improperly_configured es una excepción de Django que se utiliza para indicar que la configuración de la aplicación no es correcta o está incompleta. En este caso, si la variable de entorno SECRET_KEY no está configurada, lanzamos esta excepción para alertar al desarrollador o administrador del sistema que deben establecer esta clave antes de ejecutar la aplicación en producción. Esto ayuda a prevenir problemas de seguridad relacionados con el uso de una clave secreta predeterminada o vacía.
if not env('SECRET_KEY', default=''):
    raise ImproperlyConfigured("SECRET_KEY is not set in environment variables")


REDIS_URL = env('REDIS_URL', default='')

"""
if REDIS_URL:
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': REDIS_URL,
            'TIMEOUT': CacheTimeouts.ONE_HOUR,
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'CONNECTION_POOL_KWARGS': {'max_connections': 100},
            },
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'mattech-prod-fallback-cache',
            'TIMEOUT': CacheTimeouts.ONE_HOUR,
        }
    }
    
if REDIS_URL:
    SESSION_ENGINE = 'django.contrib.sessions.backends.cached_db'
else:
    SESSION_ENGINE = 'django.contrib.sessions.backends.db'
"""

DEBUG = False

# Security
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=31536000)  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=True)
SECURE_HSTS_PRELOAD = env.bool('SECURE_HSTS_PRELOAD', default=True)
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# Allowed hosts should be set in environment
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])

# Database optimization
DATABASES['default'].setdefault('OPTIONS', {}).setdefault('CONN_MAX_AGE', 600)
DATABASES['default']['OPTIONS'].update({'connect_timeout': 10,})

# Sentry Error Tracking (solo si está instalado)
if env('SENTRY_DSN', default=''):
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration
        sentry_sdk.init(
            dsn=env('SENTRY_DSN'),
            integrations=[DjangoIntegration()],
            traces_sample_rate=0.1,
            send_default_pii=False,
            environment='production',
        )
    except ImportError:
        print("Warning: sentry-sdk not installed. Error tracking disabled.")

# Email
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# Static files - S3 or R2
USE_S3 = env.bool('USE_S3', default=False)
USE_R2 = env.bool('USE_R2', default=False)

if USE_S3:
    # AWS S3 Settings
    AWS_ACCESS_KEY_ID = env('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = env('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = env('AWS_STORAGE_BUCKET_NAME')
    AWS_S3_REGION_NAME = env('AWS_S3_REGION_NAME', default='us-east-1')
    AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
    AWS_DEFAULT_ACL = 'public-read'
    AWS_S3_OBJECT_PARAMETERS = {
        'CacheControl': 'max-age=86400',
    }
    
    # Static and media files
    STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    
    STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/static/'
    MEDIA_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/media/'

elif USE_R2:
    # Cloudflare R2 Settings
    AWS_ACCESS_KEY_ID = env('R2_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = env('R2_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = env('R2_BUCKET_NAME')
    AWS_S3_ENDPOINT_URL = f"https://{env('R2_ACCOUNT_ID')}.r2.cloudflarestorage.com"
    AWS_DEFAULT_ACL = None
    
    STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'

# Cache - Redis with better settings
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': env('REDIS_URL'),
        'TIMEOUT': CacheTimeouts.ONE_HOUR,  # 5 minutes
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {'max_connections': 100},
        }
    }
}


#CACHES['default']['OPTIONS']['CONNECTION_POOL_KWARGS']['max_connections'] = 100

# Sessions
SESSION_COOKIE_AGE = 1209600  # 2 weeks
SESSION_COOKIE_HTTPONLY = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# Logging - send errors to Sentry
LOGGING['handlers']['file']['filename'] = env(
    'LOG_FILE_PATH',
    default=str(BASE_DIR / 'logs' / 'django.log')
)


#PROBAR PRODUCCION

"""
$env:DJANGO_SETTINGS_MODULE="config.settings.production"
python manage.py check --deploy
Remove-Item Env:DJANGO_SETTINGS_MODULE
"""