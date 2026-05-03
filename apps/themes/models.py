"""
Theme models
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.tenants.models import TenantAwareModel
from apps.core.constants import ThemeDefaults


class Theme(models.Model):
    """
    Theme template available for businesses to use
    """
    name = models.CharField(_('Name'), max_length=100)
    slug = models.SlugField(
        _('Slug'),
        unique=True
        # db_index redundante: unique=True ya crea índice
    )
    description = models.TextField(_('Description'))
    
    # Preview
    thumbnail = models.ImageField(
        _('Thumbnail'),
        upload_to='themes/thumbnails/',
        help_text=_('Preview image of the theme')
    )
    preview_url = models.URLField(
        _('Preview URL'),
        blank=True,
        help_text=_('URL to live demo')
    )
    screenshots = models.JSONField(
        _('Screenshots'),
        default=list,
        blank=True
    )
    
    # Technical details
    template_directory = models.CharField(
        _('Template Directory'),
        max_length=255,
        help_text=_('Path to theme templates (e.g., themes/modern_business/)')
    )
    version = models.CharField(_('Version'), max_length=20, default=ThemeDefaults.VERSION)
    author = models.CharField(_('Author'), max_length=100, default=ThemeDefaults.AUTHOR)
    
    # Features
    features = models.JSONField(
        _('Features'),
        default=dict,
        blank=True,
        help_text=_('Theme capabilities (e.g., {blog: true, ecommerce: false})')
    )
    supported_sections = models.JSONField(
        _('Supported Sections'),
        default=list,
        blank=True,
        help_text=_('List of section types this theme supports')
    )
    
    # Customization
    config_schema = models.JSONField(
        _('Config Schema'),
        default=dict,
        blank=True,
        help_text=_('JSON Schema for theme configuration')
    )
    default_config = models.JSONField(
        _('Default Config'),
        default=dict,
        blank=True,
        help_text=_('Default configuration values')
    )
    
    # Pricing
    is_premium = models.BooleanField(_('Is Premium'), default=False)
    price = models.DecimalField(
        _('Price'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    # Status
    is_active = models.BooleanField(_('Is Active'), default=True)
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    
    class Meta:
        db_table = 'themes'
        verbose_name = _('Theme')
        verbose_name_plural = _('Themes')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ThemeCustomization(TenantAwareModel):
    """
    Theme customization per business
    """
    theme = models.ForeignKey(
        Theme,
        on_delete=models.PROTECT,
        related_name='customizations',
        verbose_name=_('Theme')
    )
    
    # Configuration (colors, fonts, layout)
    config = models.JSONField(
        _('Configuration'),
        default=dict,
        blank=True,
        help_text=_('Theme-specific configuration (colors, fonts, etc.)')
    )
    
    # Custom code
    custom_css = models.TextField(
        _('Custom CSS'),
        blank=True,
        help_text=_('Additional CSS specific to this business')
    )
    custom_js = models.TextField(
        _('Custom JavaScript'),
        blank=True,
        help_text=_('Additional JavaScript for this business')
    )
    header_code = models.TextField(
        _('Header Code'),
        blank=True,
        help_text=_('Code to inject in <head> (analytics, fonts, etc.)')
    )
    footer_code = models.TextField(
        _('Footer Code'),
        blank=True,
        help_text=_('Code to inject before </body>')
    )
    
    # Compiled/cached versions
    compiled_css = models.TextField(_('Compiled CSS'), blank=True, editable=False)
    last_compiled_at = models.DateTimeField(
        _('Last Compiled'),
        null=True,
        blank=True,
        editable=False
    )
    
    class Meta:
        db_table = 'theme_customizations'
        verbose_name = _('Theme Customization')
        verbose_name_plural = _('Theme Customizations')
        unique_together = [('business', 'theme')]
    
    def __str__(self):
        return f"{self.business.name} - {self.theme.name}"
    
    def compile_css(self):
        """Compile custom CSS with variables from config"""
        # TODO: Implement CSS compilation with variables
        pass
