"""
Core middleware
"""
import pytz
from django.utils import timezone


class TimezoneMiddleware:
    """
    Middleware to set timezone based on user preference or business timezone
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'timezone'):
            tz = request.user.timezone
            if tz:
                timezone.activate(pytz.timezone(tz))
        elif hasattr(request, 'tenant') and request.tenant:
            # Use tenant timezone if available
            if hasattr(request.tenant, 'settings'):
                tz = request.tenant.settings.get('timezone')
                if tz:
                    timezone.activate(pytz.timezone(tz))
        
        response = self.get_response(request)
        timezone.deactivate()
        return response
