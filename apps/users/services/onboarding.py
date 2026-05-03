"""
Onboarding service - handles user and business registration.

This module encapsulates the business logic for registering a new business owner.
It ensures data consistency through transactions and validates domain rules.
"""

from django.db import IntegrityError, transaction
from django.contrib.auth import get_user_model

from apps.users.models import UserBusinessRole
from apps.business.models import Business
from apps.themes.models import Theme


User = get_user_model()


class OnboardingError(Exception):
    """Base exception for onboarding-related errors."""
    pass


class NoActiveThemeError(OnboardingError):
    """Raised when no active themes are available for business registration."""
    pass


def register_business_owner(*, email, password, business_name):
    """
    Register a new business owner with a business and default theme.
    
    This function creates a complete onboarding transaction:
    1. Creates a User with email and password.
    2. Resolves a default Theme for the business.
    3. Creates a Business owned by the user.
    4. Assigns OWNER role to the user in the business.
    5. Sets the user's current_business context.
    
    Args:
        email (str): User's email (will be used as username).
        password (str): User's password (should be validated by caller).
        business_name (str): Name of the business (should be validated by caller).
    
    Returns:
        dict: {
            'user': User instance,
            'business': Business instance,
            'role': UserBusinessRole instance,
        }
    
    Raises:
        NoActiveThemeError: If no active themes are available.
        OnboardingError: If registration fails due to business logic error.
        
    Note:
        This function uses transaction.atomic() to ensure consistency.
        If any step fails, the entire transaction is rolled back.
    """
    
    try:
        with transaction.atomic():
            user = _create_user(email=email, password=password)
            theme = _resolve_default_theme()
            business = _create_business(owner=user, business_name=business_name, theme=theme)
            role = _attach_owner_role(user=user, business=business)
            
            # Set user's current business context
            user.current_business = business
            user.save(update_fields=['current_business'])
            
            return {
                'user': user,
                'business': business,
                'role': role,
            }
    
    except NoActiveThemeError:
        raise
    except IntegrityError as exc:
        # Covers duplicated email/username/business unique constraints.
        raise OnboardingError('Este correo o nombre de negocio ya esta registrado.') from exc
    except Exception as exc:
        raise OnboardingError(f'Error al registrar el negocio: {str(exc)}')


def _create_user(*, email, password):
    """
    Create a user with email and password.
    
    Args:
        email (str): User's email.
        password (str): User's password.
    
    Returns:
        User: The created user instance.
    """
    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        first_name='',
        last_name='',
    )
    return user


def _resolve_default_theme():
    """
    Resolve a default theme for new businesses.
    
    Strategy:
    1. Try to get the 'modern_business' theme (configured default).
    2. If not found, get any active theme.
    3. If none exist, raise NoActiveThemeError.
    
    Returns:
        Theme: The resolved theme instance.
    
    Raises:
        NoActiveThemeError: If no active themes are available.
    """
    default_slug = 'modern_business'
    
    theme = Theme.objects.filter(
        slug=default_slug,
        is_active=True
    ).first()
    
    if theme is None:
        theme = Theme.objects.filter(
            is_active=True
        ).order_by('id').first()
    
    if theme is None:
        raise NoActiveThemeError(
            'No hay plantillas activas disponibles. '
            'Contacta al administrador para resolver este problema.'
        )
    
    return theme


def _create_business(*, owner, business_name, theme):
    """
    Create a business with owner and theme.
    
    Args:
        owner (User): The business owner.
        business_name (str): Name of the business.
        theme (Theme): The theme for the business.
    
    Returns:
        Business: The created business instance.
    """
    business = Business.objects.create(
        name=business_name,
        owner=owner,
        theme=theme,
    )
    return business


def _attach_owner_role(*, user, business):
    """
    Create UserBusinessRole with OWNER for the user in the business.
    
    Args:
        user (User): The user.
        business (Business): The business.
    
    Returns:
        UserBusinessRole: The created role instance.
    """
    role = UserBusinessRole.objects.create(
        user=user,
        business=business,
        role=UserBusinessRole.Role.OWNER,
    )
    return role
               