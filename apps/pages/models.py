"""
Page models - Content management
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.tenants.models import TenantAwareModel
from apps.core.constants import PageDefaults
from apps.core.url_utils import URLBuilder


class Page(TenantAwareModel, BaseModel):
    """
    Individual page within a business website
    """
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        PUBLISHED = 'published', _('Published')
        ARCHIVED = 'archived', _('Archived')
    
    title = models.CharField(_('Title'), max_length=255)
    slug = models.SlugField(_('Slug'), max_length=255, db_index=True)
    
    # SEO
    meta_description = models.CharField(
        _('Meta Description'),
        max_length=160,
        blank=True
    )
    seo_title = models.CharField(_('SEO Title'), max_length=70, blank=True)
    seo_keywords = models.JSONField(_('SEO Keywords'), default=list, blank=True)
    og_image = models.ForeignKey(
        'media_library.MediaFile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='og_pages',
        verbose_name=_('OG Image')
    )
    
    # Content structure
    layout = models.CharField(
        _('Layout'),
        max_length=50,
        default=PageDefaults.LAYOUT,
        help_text=_('Page layout type')
    )
    sections = models.JSONField(
        _('Sections'),
        default=list,
        blank=True,
        help_text=_('Ordered list of section IDs')
    )
    
    # Status
    status = models.CharField(
        _('Status'),
        max_length=20,
        choices=Status.choices,
        default=PageDefaults.STATUS,
        db_index=True
    )
    is_homepage = models.BooleanField(_('Is Homepage'), default=False, db_index=True)
    
    # Versioning
    version = models.IntegerField(_('Version'), default=PageDefaults.VERSION)
    previous_version = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='versions',
        verbose_name=_('Previous Version')
    )
    
    # Publishing
    published_at = models.DateTimeField(_('Published at'), null=True, blank=True)
    published_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='published_pages',
        verbose_name=_('Published by')
    )
    
    class Meta:
        db_table = 'pages'
        verbose_name = _('Page')
        verbose_name_plural = _('Pages')
        unique_together = [('business', 'slug')]
        indexes = [
            models.Index(fields=['business', 'status']),
            models.Index(fields=['business', 'is_homepage']),
            # slug ya está indexado por unique_together
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.business.name} - {self.title}"
    
    def get_absolute_url(self):
        if self.is_homepage:
            return f"https://{self.business.primary_domain}/"
        return f"https://{self.business.primary_domain}/{self.slug}/"


class Section(TenantAwareModel):
    """
    Section within a page (Hero, Features, Contact, etc.)
    """
    page = models.ForeignKey(
        Page,
        on_delete=models.CASCADE,
        related_name='page_sections',
        verbose_name=_('Page')
    )
    
    section_type = models.CharField(
        _('Section Type'),
        max_length=50,
        help_text=_('Type of section (hero, features, contact, etc.)')
    )
    title = models.CharField(_('Title'), max_length=255, blank=True)
    
    # Content (flexible JSON structure)
    content = models.JSONField(
        _('Content'),
        default=dict,
        help_text=_('Section content as JSON')
    )
    
    # Layout
    order = models.IntegerField(_('Order'), default=0)
    is_visible = models.BooleanField(_('Is Visible'), default=True)
    
    # Styling
    background_color = models.CharField(_('Background Color'), max_length=7, blank=True)
    background_image = models.ForeignKey(
        'media_library.MediaFile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='section_backgrounds',
        verbose_name=_('Background Image')
    )
    custom_css_class = models.CharField(
        _('Custom CSS Class'),
        max_length=100,
        blank=True
    )
    
    class Meta:
        db_table = 'page_sections'
        verbose_name = _('Section')
        verbose_name_plural = _('Sections')
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f"{self.page.title} - {self.section_type} ({self.order})"
