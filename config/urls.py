"""
Main URL Configuration for MatTech Platform
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
"""
Main URL Configuration for MatTech Platform
"""

urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # API
    path('api/v1/', include('apps.api.urls')),

    # Catalog workspace routes with global namespace compatibility
    path('app/catalog/', include(('apps.catalog.urls', 'catalog'), namespace='catalog')),

    # Public website (showcase)
    path('', include('config.urls_public')),
]

# API Documentation (solo si drf_spectacular está instalado)
try:
    from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

    urlpatterns += [
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
        path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    ]

except ImportError:
    pass


# Static and Media files in development
if settings.DEBUG:

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    # Debug Toolbar
    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns


# Admin site customization
admin.site.site_header = "MatTech Administration"
admin.site.site_title = "MatTech Admin"
admin.site.index_title = "Welcome to MatTech Platform"