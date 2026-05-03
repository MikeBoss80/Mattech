"""
Authorization mixins and decorators for views.

These provide reusable authorization layer for checking user capabilities
before granting access to actions or data.
"""

from functools import wraps
from typing import Union, List

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponseForbidden

from apps.core.permissions import user_has_capability, user_has_any_capability


class PermissionRequiredMixin(LoginRequiredMixin):
    """Mixin that checks if user has required capability before granting access.
    
    Usage in class-based view:
        class MyView(PermissionRequiredMixin, View):
            required_capability = 'leads.update_status'
    
    Can also use required_any_capability for OR logic:
        required_any_capability = ['leads.export', 'analytics.export']
    """

    login_url = reverse_lazy('showcase:login')
    
    # Single capability required (AND logic)
    required_capability: str = None
    
    # Any of these capabilities required (OR logic)
    required_any_capability: List[str] = None
    
    # Optional: redirect URL when permission denied (default: 403 Forbidden)
    permission_denied_url: str = None
    
    # Optional: message to show when permission denied
    permission_denied_message: str = None

    def check_capability(self, user, business=None) -> bool:
        """Override to customize capability checking logic."""
        if self.required_capability:
            return user_has_capability(user, self.required_capability, business)
        elif self.required_any_capability:
            return user_has_any_capability(user, self.required_any_capability, business)
        return True

    def dispatch(self, request, *args, **kwargs):
        """Check capabilities before dispatching to handler."""
        if not request.user.is_authenticated:
            return redirect(self.login_url)

        business = kwargs.get('business') or getattr(request.user, 'current_business', None)
        
        if not self.check_capability(request.user, business):
            if self.permission_denied_message:
                messages.error(request, self.permission_denied_message)
            
            if self.permission_denied_url:
                return redirect(self.permission_denied_url)
            
            return HttpResponseForbidden(
                'No tienes permiso para realizar esta acción.'
            )

        return super().dispatch(request, *args, **kwargs)


class CapabilityRequiredMixin(PermissionRequiredMixin):
    """Alias for PermissionRequiredMixin for consistency in naming."""
    pass


def capability_required(capability: Union[str, List[str]]):
    """Decorator for function-based views that checks capability.
    
    Usage:
        @capability_required('leads.update_status')
        def my_view(request, ...):
            ...
    
    Or with multiple capabilities (OR logic):
        @capability_required(['leads.export', 'analytics.export'])
        def my_view(request, ...):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(reverse_lazy('showcase:login'))

            business = getattr(request.user, 'current_business', None)
            
            # Handle single capability or list
            if isinstance(capability, str):
                has_access = user_has_capability(request.user, capability, business)
            else:
                has_access = user_has_any_capability(request.user, capability, business)
            
            if not has_access:
                messages.error(request, 'No tienes permiso para realizar esta acción.')
                return HttpResponseForbidden(
                    'No tienes permiso para realizar esta acción.'
                )
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def capability_check(user, capability: Union[str, List[str]], business=None) -> bool:
    """Simple helper to check capability in any context.
    
    Usage:
        if capability_check(request.user, 'leads.update_status'):
            # Allow action
    """
    if isinstance(capability, str):
        return user_has_capability(user, capability, business)
    else:
        return user_has_any_capability(user, capability, business)
