"""
Core context processors
"""
from django.conf import settings
from apps.core.permissions import user_has_capability, Capabilities


def site_settings(request):
    """
    Makes MatTech settings available in all templates
    """
    return {
        'SITE_NAME': settings.MATTECH_SETTINGS['SITE_NAME'],
        'SITE_DOMAIN': settings.MATTECH_SETTINGS['SITE_DOMAIN'],
        'ADMIN_EMAIL': settings.MATTECH_SETTINGS['ADMIN_EMAIL'],
    }


def user_capabilities(request):
    """
    Makes user capability checks available in all templates.
    
    Usage in templates:
        {% if user_can.leads.update_status %}
            <button>Update Status</button>
        {% endif %}
    """
    if not request.user.is_authenticated:
        return {'user_can': {}}
    
    # Create a dynamic object that allows dot notation access to capabilities
    class CapabilityChecker:
        def __init__(self, user, request):
            self.user = user
            self.request = request
            self.business = getattr(user, 'current_business', None)
        
        def _check(self, capability):
            return user_has_capability(self.user, capability, self.business)
        
        # Leads capabilities
        @property
        def leads(self):
            return type('Leads', (), {
                'list': self._check(Capabilities.LEADS_LIST),
                'view': self._check(Capabilities.LEADS_VIEW),
                'update_status': self._check(Capabilities.LEADS_UPDATE_STATUS),
                'add_note': self._check(Capabilities.LEADS_ADD_NOTE),
                'export': self._check(Capabilities.LEADS_EXPORT),
            })()
        
        # Pages capabilities
        @property
        def pages(self):
            return type('Pages', (), {
                'list': self._check(Capabilities.PAGES_LIST),
                'view': self._check(Capabilities.PAGES_VIEW),
                'create': self._check(Capabilities.PAGES_CREATE),
                'edit': self._check(Capabilities.PAGES_EDIT),
                'delete': self._check(Capabilities.PAGES_DELETE),
                'publish': self._check(Capabilities.PAGES_PUBLISH),
            })()
        
        # Users capabilities
        @property
        def users(self):
            return type('Users', (), {
                'list': self._check(Capabilities.USERS_LIST),
                'invite': self._check(Capabilities.USERS_INVITE),
                'change_role': self._check(Capabilities.USERS_CHANGE_ROLE),
                'remove': self._check(Capabilities.USERS_REMOVE),
            })()
        
        # Domain capabilities
        @property
        def domain(self):
            return type('Domain', (), {
                'view': self._check(Capabilities.DOMAIN_VIEW),
                'connect': self._check(Capabilities.DOMAIN_CONNECT),
                'edit_dns': self._check(Capabilities.DOMAIN_EDIT_DNS),
            })()
        
        # Settings capabilities
        @property
        def settings(self):
            return type('Settings', (), {
                'view': self._check(Capabilities.SETTINGS_VIEW),
                'edit': self._check(Capabilities.SETTINGS_EDIT),
                'billing': self._check(Capabilities.SETTINGS_BILLING),
            })()
        
        # Analytics capabilities
        @property
        def analytics(self):
            return type('Analytics', (), {
                'view': self._check(Capabilities.ANALYTICS_VIEW),
                'export': self._check(Capabilities.ANALYTICS_EXPORT),
            })()
    
    return {
        'user_can': CapabilityChecker(request.user, request),
    }
