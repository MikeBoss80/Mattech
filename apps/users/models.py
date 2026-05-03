"""
Custom User Model and related models
"""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TimeStampedModel


class User(AbstractUser):
    """
    Custom User Model
    """
    
    class Language(models.TextChoices):
        SPANISH = 'es', 'Español'
        ENGLISH = 'en', 'English'
    
    uuid = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
        # db_index redundante: unique=True ya crea índice
    )
    
    # Profile
    phone = models.CharField(_('Phone'), max_length=20, blank=True)
    avatar = models.ImageField(
        _('Avatar'),
        upload_to='avatars/',
        blank=True,
        null=True
    )
    bio = models.TextField(_('Bio'), blank=True)
    
    # Preferences
    timezone = models.CharField(
        _('Timezone'),
        max_length=50,
        #BOGOTA, LIMA, QUITO, RIO_BRANCO
        default='America/Bogota'
    )
    language = models.CharField(
        _('Language'),
        max_length=5,
        default=Language.SPANISH,
        choices=Language.choices
    )
    
    # Settings
    preferences = models.JSONField(
        _('Preferences'),
        default=dict,
        blank=True
    )
    
    # Multi-tenant: Current business context
    current_business = models.ForeignKey(
        'business.Business',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_users',
        verbose_name=_('Current Business')
    )
    
    # Metadata
    email_verified = models.BooleanField(_('Email verified'), default=False)
    email_verified_at = models.DateTimeField(
        _('Email verified at'),
        null=True,
        blank=True
    )
    
    last_login_ip = models.GenericIPAddressField(
        _('Last login IP'),
        null=True,
        blank=True
    )
    
    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        indexes = [
            models.Index(fields=['email']),
            # uuid ya tiene índice por unique=True
        ]
    
    def __str__(self):
        return self.email or self.username
    
    def get_full_name(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email
    
    def get_businesses(self):
        """Get all businesses this user has access to"""
        return self.business_roles.filter(
            business__is_active=True
        ).select_related('business')
    
    def has_business_access(self, business):
        """Check if user has access to a business"""
        return self.business_roles.filter(
            business=business,
            business__is_active=True
        ).exists()
    
    def get_role_in_business(self, business):
        """Get user's role in a specific business"""
        try:
            role = self.business_roles.get(business=business)
            return role.role
        except UserBusinessRole.DoesNotExist:
            return None


class UserBusinessRole(TimeStampedModel):
    """
    Relationship between User and Business with role
    A user can have access to multiple businesses with different roles
    """
    
    class Role(models.TextChoices):
        OWNER = 'owner', _('Owner')
        ADMIN = 'admin', _('Administrator')
        EDITOR = 'editor', _('Editor')
        VIEWER = 'viewer', _('Viewer')
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='business_roles',
        verbose_name=_('User')
    )
    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='user_roles',
        verbose_name=_('Business')
    )
    role = models.CharField(
        _('Role'),
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER
    )
    
    # Granular permissions (optional)
    permissions = models.JSONField(
        _('Custom Permissions'),
        default=dict,
        blank=True,
        help_text=_('Granular permissions for this user in this business')
    )
    
    # Invitation tracking
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invited_users',
        verbose_name=_('Invited by')
    )
    invitation_accepted_at = models.DateTimeField(
        _('Invitation accepted at'),
        null=True,
        blank=True
    )
    
    is_active = models.BooleanField(_('Is active'), default=True)
    
    class Meta:
        db_table = 'user_business_roles'
        verbose_name = _('User Business Role')
        verbose_name_plural = _('User Business Roles')
        unique_together = [('user', 'business')]
        indexes = [
            # ('user', 'business') ya tiene índice por unique_together
            models.Index(fields=['business', 'role']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.business.name} ({self.get_role_display()})"
    
    def can_manage_users(self):
        """Check if this role can manage other users"""
        return self.role in [self.Role.OWNER, self.Role.ADMIN]
    
    def can_edit_content(self):
        """Check if this role can edit content"""
        return self.role in [self.Role.OWNER, self.Role.ADMIN, self.Role.EDITOR]
    
    def can_view_analytics(self):
        """Check if this role can view analytics"""
        return self.role in [self.Role.OWNER, self.Role.ADMIN]
