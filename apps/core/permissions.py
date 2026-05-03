"""
Permission and capability system for MatTech SaaS.

This module defines all capabilities (granular permissions) across modules,
and provides utilities to check capabilities based on user roles.

Capability naming convention: {module}.{action}
Example: leads.update_status, users.invite, pages.publish
"""

from typing import Set, List
from rest_framework.permissions import BasePermission
from apps.users.models import UserBusinessRole


class IsBusinessOwnerOrManager(BasePermission):
    """
    DRF permission class that checks if user is owner or manager of current business.
    
    Allows GET/POST/PUT/PATCH/DELETE for:
    - Business owners
    - Admin/Editor roles
    
    Denies for:
    - Viewers
    - Unauthenticated users
    """
    
    message = 'No tienes permiso para acceder a este recurso.'

    def has_permission(self, request, view):
        """
        Check if user is authenticated and has owner/manager role in current business.
        """
        # User must be authenticated
        if not request.user or not request.user.is_authenticated:
            return False

        # User must have a current_business set
        if not hasattr(request.user, 'current_business') or not request.user.current_business:
            return False

        # Check user's role in current business
        try:
            user_role = request.user.business_roles.get(
                business=request.user.current_business
            )
            # Allow owner, admin, editor. Deny viewer.
            return user_role.role in [
                UserBusinessRole.Role.OWNER,
                UserBusinessRole.Role.ADMIN,
                UserBusinessRole.Role.EDITOR,
            ]
        except UserBusinessRole.DoesNotExist:
            return False


class Capabilities:
    """Centralized definition of all system capabilities.
    
    Organize by module to maintain clarity and scalability.
    """

    # LEADS module
    LEADS_LIST = 'leads.list'
    LEADS_VIEW = 'leads.view'
    LEADS_UPDATE_STATUS = 'leads.update_status'
    LEADS_ADD_NOTE = 'leads.add_note'
    LEADS_EXPORT = 'leads.export'
    LEADS_MANAGE_PUBLIC_CAPTURE = 'leads.manage_public_capture'

    # PAGES module
    PAGES_LIST = 'pages.list'
    PAGES_VIEW = 'pages.view'
    PAGES_CREATE = 'pages.create'
    PAGES_EDIT = 'pages.edit'
    PAGES_DELETE = 'pages.delete'
    PAGES_PUBLISH = 'pages.publish'

    # USERS module
    USERS_LIST = 'users.list'
    USERS_INVITE = 'users.invite'
    USERS_CHANGE_ROLE = 'users.change_role'
    USERS_REMOVE = 'users.remove'

    # DOMAIN module
    DOMAIN_VIEW = 'domain.view'
    DOMAIN_CONNECT = 'domain.connect'
    DOMAIN_EDIT_DNS = 'domain.edit_dns'

    # SETTINGS module
    SETTINGS_VIEW = 'settings.view'
    SETTINGS_EDIT = 'settings.edit'
    SETTINGS_BILLING = 'settings.billing'

    # ANALYTICS module
    ANALYTICS_VIEW = 'analytics.view'
    ANALYTICS_EXPORT = 'analytics.export'


class RoleCapabilities:
    """Maps roles to their allowed capabilities.
    
    This is the single source of truth for role permissions.
    Easily extendable for new roles and capabilities.
    """

    # OWNER: Full access to all capabilities
    OWNER_CAPABILITIES: Set[str] = {
        # Leads
        Capabilities.LEADS_LIST,
        Capabilities.LEADS_VIEW,
        Capabilities.LEADS_UPDATE_STATUS,
        Capabilities.LEADS_ADD_NOTE,
        Capabilities.LEADS_EXPORT,
        Capabilities.LEADS_MANAGE_PUBLIC_CAPTURE,
        # Pages
        Capabilities.PAGES_LIST,
        Capabilities.PAGES_VIEW,
        Capabilities.PAGES_CREATE,
        Capabilities.PAGES_EDIT,
        Capabilities.PAGES_DELETE,
        Capabilities.PAGES_PUBLISH,
        # Users
        Capabilities.USERS_LIST,
        Capabilities.USERS_INVITE,
        Capabilities.USERS_CHANGE_ROLE,
        Capabilities.USERS_REMOVE,
        # Domain
        Capabilities.DOMAIN_VIEW,
        Capabilities.DOMAIN_CONNECT,
        Capabilities.DOMAIN_EDIT_DNS,
        # Settings
        Capabilities.SETTINGS_VIEW,
        Capabilities.SETTINGS_EDIT,
        Capabilities.SETTINGS_BILLING,
        # Analytics
        Capabilities.ANALYTICS_VIEW,
        Capabilities.ANALYTICS_EXPORT,
    }

    # MEMBER: Operational access, no admin/billing
    MEMBER_CAPABILITIES: Set[str] = {
        # Leads
        Capabilities.LEADS_LIST,
        Capabilities.LEADS_VIEW,
        Capabilities.LEADS_UPDATE_STATUS,
        Capabilities.LEADS_ADD_NOTE,
        # Pages
        Capabilities.PAGES_LIST,
        Capabilities.PAGES_VIEW,
        Capabilities.PAGES_CREATE,
        Capabilities.PAGES_EDIT,
        Capabilities.PAGES_PUBLISH,
        # Analytics (read-only)
        Capabilities.ANALYTICS_VIEW,
    }

    # VIEWER: Read-only access
    VIEWER_CAPABILITIES: Set[str] = {
        Capabilities.LEADS_LIST,
        Capabilities.LEADS_VIEW,
        Capabilities.PAGES_LIST,
        Capabilities.PAGES_VIEW,
        Capabilities.ANALYTICS_VIEW,
    }

    @staticmethod
    def get_capabilities_for_role(role: str) -> Set[str]:
        """Get all capabilities allowed for a given role.
        
        Args:
            role: UserBusinessRole.Role choice value (owner, admin, editor, viewer)
        
        Returns:
            Set of capability strings allowed for this role
        """
        if role == UserBusinessRole.Role.OWNER:
            return RoleCapabilities.OWNER_CAPABILITIES
        elif role in [UserBusinessRole.Role.ADMIN, UserBusinessRole.Role.EDITOR]:
            # Admin and Editor map to Member capabilities for now
            return RoleCapabilities.MEMBER_CAPABILITIES
        else:  # VIEWER or unknown
            return RoleCapabilities.VIEWER_CAPABILITIES


def user_has_capability(user, capability: str, business=None) -> bool:
    """Check if user has a specific capability.
    
    Args:
        user: Django user instance
        capability: Capability string (e.g., 'leads.update_status')
        business: Optional business context (defaults to user's current_business)
    
    Returns:
        True if user has the capability, False otherwise
    """
    if not user or not user.is_authenticated:
        return False

    # Use provided business or fall back to user's current business
    current_business = business or getattr(user, 'current_business', None)
    
    # For platform-level operations (no business context), owner of MATTECH
    if not current_business:
        # Only MATTECH admins have platform-level capabilities
        return False

    # Get user's role in this business
    try:
        user_role = user.business_roles.get(business=current_business)
        allowed_capabilities = RoleCapabilities.get_capabilities_for_role(user_role.role)
        return capability in allowed_capabilities
    except UserBusinessRole.DoesNotExist:
        return False


def user_has_any_capability(user, capabilities: List[str], business=None) -> bool:
    """Check if user has any of the provided capabilities.
    
    Args:
        user: Django user instance
        capabilities: List of capability strings
        business: Optional business context
    
    Returns:
        True if user has at least one of the capabilities
    """
    return any(user_has_capability(user, cap, business) for cap in capabilities)


def user_has_all_capabilities(user, capabilities: List[str], business=None) -> bool:
    """Check if user has all of the provided capabilities.
    
    Args:
        user: Django user instance
        capabilities: List of capability strings
        business: Optional business context
    
    Returns:
        True if user has all capabilities
    """
    return all(user_has_capability(user, cap, business) for cap in capabilities)
