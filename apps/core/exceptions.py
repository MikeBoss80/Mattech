"""
Custom exceptions
"""


class TenantNotFoundError(Exception):
    """Raised when tenant cannot be identified"""
    pass


class TenantInactiveError(Exception):
    """Raised when tenant exists but is inactive"""
    pass


class ComponentNotFoundError(Exception):
    """Raised when component doesn't exist"""
    pass


class ComponentNotAllowedError(Exception):
    """Raised when business doesn't have access to component"""
    pass


class StorageLimitExceededError(Exception):
    """Raised when file upload exceeds storage limit"""
    pass


class PageLimitExceededError(Exception):
    """Raised when page creation exceeds plan limit"""
    pass
