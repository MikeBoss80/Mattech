"""
Component models - Modular features system
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TimeStampedModel
from apps.tenants.models import TenantAwareModel
from apps.core.constants import ComponentDefaults


class Component(models.Model):
    """
    Reusable component/feature available in the platform
    """
    
    class Category(models.TextChoices):
        CONTENT = 'content', _('Content')
        MEDIA = 'media', _('Media')
        FORMS = 'forms', _('Forms')
        ECOMMERCE = 'ecommerce', _('E-commerce')
        BOOKING = 'booking', _('Booking')
        MEMBERSHIP = 'membership', _('Membership')
        SOCIAL = 'social', _('Social')
        ANALYTICS = 'analytics', _('Analytics')
        OTHER = 'other', _('Other')
    
    class RequiredPlan(models.TextChoices):
        BASIC = 'basic', _('Basic')
        PROFESSIONAL = 'professional', _('Professional')
        ENTERPRISE = 'enterprise', _('Enterprise')
    
    slug = models.SlugField(
        _('Slug'),
        unique=True
        # db_index redundante: unique=True ya crea índice
    )
    name = models.CharField(_('Name'), max_length=100)
    description = models.TextField(_('Description'))
    category = models.CharField(
        _('Category'),
        max_length=50,
        choices=Category.choices,
        default=ComponentDefaults.CATEGORY
    )
    
    # Template/rendering
    template_path = models.CharField(
        _('Template Path'),
        max_length=255,
        help_text=_('Path to component template')
    )
    
    # Availability
    is_premium = models.BooleanField(_('Is Premium'), default=False)
    required_plan = models.CharField(
        _('Required Plan'),
        max_length=20,
        default=ComponentDefaults.REQUIRED_PLAN,
        choices=RequiredPlan.choices
    )
    
    # Configuration
    config_schema = models.JSONField(
        _('Config Schema'),
        default=dict,
        blank=True,
        help_text=_('JSON Schema for component configuration')
    )
    default_config = models.JSONField(
        _('Default Config'),
        default=dict,
        blank=True
    )
    
    # Status
    is_active = models.BooleanField(_('Is Active'), default=True)
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    
    class Meta:
        db_table = 'components'
        verbose_name = _('Component')
        verbose_name_plural = _('Components')
        ordering = ['category', 'name']
    
    def __str__(self):
        return self.name


class BusinessComponent(TenantAwareModel):
    """
    Components activated for a specific business
    """
    component = models.ForeignKey(
        Component,
        on_delete=models.CASCADE,
        related_name='business_components',
        verbose_name=_('Component')
    )
    
    # Custom configuration for this business
    config = models.JSONField(
        _('Configuration'),
        default=dict,
        blank=True
    )
    
    # Custom code (for advanced customization)
    custom_code = models.TextField(_('Custom Code'), blank=True)
    
    # Status
    is_active = models.BooleanField(_('Is Active'), default=True)
    order = models.IntegerField(_('Order'), default=0, help_text=_('Display order'))
    
    class Meta:
        db_table = 'business_components'
        verbose_name = _('Business Component')
        verbose_name_plural = _('Business Components')
        unique_together = [('business', 'component')]
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f"{self.business.name} - {self.component.name}"


class CustomFeature(TenantAwareModel):
    """
    100% custom feature unique to one business
    """
    name = models.CharField(_('Name'), max_length=100)
    slug = models.SlugField(_('Slug'))
    description = models.TextField(_('Description'), blank=True)
    
    # Custom code
    template_code = models.TextField(
        _('Template Code'),
        help_text=_('HTML template for this feature')
    )
    css_code = models.TextField(_('CSS Code'), blank=True)
    js_code = models.TextField(_('JavaScript Code'), blank=True)
    
    # Configuration
    config = models.JSONField(_('Configuration'), default=dict, blank=True)
    
    # Integration
    api_endpoints = models.JSONField(
        _('API Endpoints'),
        default=list,
        blank=True,
        help_text=_('External APIs this feature uses')
    )
    webhooks = models.JSONField(_('Webhooks'), default=list, blank=True)
    
    # Status
    is_active = models.BooleanField(_('Is Active'), default=True)
    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_('Created By')
    )
    
    class Meta:
        db_table = 'custom_features'
        verbose_name = _('Custom Feature')
        verbose_name_plural = _('Custom Features')
        unique_together = [('business', 'slug')]
    
    def __str__(self):
        return f"{self.business.name} - {self.name}"
