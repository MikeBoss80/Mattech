"""
Multi-Tenant Middleware
Critical component that detects which tenant (business) the request is for
"""
from django.core.cache import cache
from django.conf import settings
from django.db.models import Q
from apps.core.exceptions import TenantNotFoundError, TenantInactiveError


class TenantMiddleware:
    """
    Middleware to detect and inject tenant into request
    
    Detection methods (in order):
    1. Custom domain (e.g., restaurante.com)
    2. Subdomain (e.g., restaurante.mattech.com)
    3. Path prefix (e.g., /business/restaurante/)
    4. Header for API (X-Tenant-Slug)
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.platform_domains = [
            'mattech.com',
            'www.mattech.com',
            'localhost',
            '127.0.0.1',
            'mattech.test',
        ]
    
    def __call__(self, request):
        # Detect tenant
        tenant = self.get_tenant(request)
        
        # Inject tenant into request
        request.tenant = tenant
        
        # Change URLconf ONLY when there's a tenant
        # For showcase site (no tenant), use default URLconf (config.urls)
        if tenant:
            request.urlconf = 'config.urls_tenant'
        # If no tenant, leave urlconf as default (don't override)
        
        response = self.get_response(request)
        return response
    
    def get_tenant(self, request):
        """
        Determine tenant from request
        Returns Business instance or None
        """
        # Get host from request
        host = request.get_host().split(':')[0].lower()
        
        # Exclude platform domains (showcase site)
        if host in self.platform_domains:
            return None
        
        # Check cache first
        cache_key = f"tenant:domain:{host}"
        tenant = cache.get(cache_key)
        
        if tenant is not None:
            if tenant == 'NOT_FOUND':
                return None
            return tenant
        
        # Import here to avoid circular import
        from apps.business.models import Business
        
        # 1. Try custom domain
        tenant = Business.objects.filter(
            Q(primary_domain=host) | Q(custom_domains__contains=[host]),
            is_active=True
        ).select_related('theme', 'owner').first()
        
        if tenant:
            cache.set(cache_key, tenant, timeout=3600)
            return tenant
        
        # 2. Try subdomain (e.g., restaurante.mattech.com)
        parts = host.split('.')
        if len(parts) >= 2:
            subdomain = parts[0]
            
            # Skip www
            if subdomain == 'www':
                return None
            
            tenant = Business.objects.filter(
                slug=subdomain,
                is_active=True
            ).select_related('theme', 'owner').first()
            
            if tenant:
                cache.set(cache_key, tenant, timeout=3600)
                return tenant
        
        # 3. Check header for API requests
        tenant_slug = request.headers.get('X-Tenant-Slug')
        if tenant_slug:
            tenant = Business.objects.filter(
                slug=tenant_slug,
                is_active=True
            ).select_related('theme', 'owner').first()
            
            if tenant:
                # Don't cache header-based lookups
                return tenant
        
        # No tenant found - cache negative result
        cache.set(cache_key, 'NOT_FOUND', timeout=300)  # 5 min
        return None
    
    def process_exception(self, request, exception):
        """Handle tenant-related exceptions"""
        if isinstance(exception, (TenantNotFoundError, TenantInactiveError)):
            # You can return a custom response here
            pass
        return None
