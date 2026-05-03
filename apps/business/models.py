"""
Business Model - The core tenant entity
Each Business represents one client's website
"""
from django.db import models, IntegrityError
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from apps.core.models import BaseModel
from django.core.cache import cache
from apps.tenants.cache_keys import CacheKeys
from django.db.models import Sum
from apps.media_library.models import MediaFile
from django.conf import settings
from django.utils import timezone
from apps.core.constants import BusinessDefaults, RetryConfig
from apps.core.storage_utils import StorageConverter, StorageCalculator
from apps.core.url_utils import URLBuilder


class Business(BaseModel):
    """
    Business entity - represents one tenant (client)
    This is the main model for multi-tenancy
    """
    
    class Status(models.TextChoices):
        TRIAL = 'trial', _('Trial')
        ACTIVE = 'active', _('Active')
        SUSPENDED = 'suspended', _('Suspended')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class Plan(models.TextChoices):
        BASIC = 'basic', _('Basic')
        PROFESSIONAL = 'professional', _('Professional')
        ENTERPRISE = 'enterprise', _('Enterprise')
    
    # === Basic Information ===
    name = models.CharField(
        _('Business Name'),
        max_length=255,
        help_text=_('Full business name')
    )
    slug = models.SlugField(
        _('Slug'),
        max_length=255,
        unique=True,
        db_index=True,
        help_text=_('Used in subdomain: slug.mattech.com')
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        help_text=_('Short description of the business')
    )
    logo = models.ImageField(
        _('Logo'),
        upload_to='business/logos/',
        blank=True,
        null=True
    )
    
    # === Domains ===
    primary_domain = models.CharField(
        _('Primary Domain'),
        max_length=255,
        unique=True,
        db_index=True,
        help_text=_('Main domain for this business (e.g., restaurante.mattech.com or custom.com)')
    )
    custom_domains = models.JSONField(
        _('Custom Domains'),
        default=list,
        blank=True,
        help_text=_('Additional custom domains pointing to this business')
    )
    
    # === Ownership ===
    owner = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='owned_businesses',
        verbose_name=_('Owner')
    )
    
    # === Theme & Appearance ===
    theme = models.ForeignKey(
        'themes.Theme',
        on_delete=models.PROTECT,
        related_name='businesses',
        verbose_name=_('Theme')
    )
    
    # === Plan & Billing ===
    plan = models.CharField(
        _('Plan'),
        max_length=20,
        default=BusinessDefaults.PLAN,
        choices=Plan.choices
    )
    
    # === Status ===
    status = models.CharField(
        _('Status'),
        max_length=20,
        choices=Status.choices,
        default=BusinessDefaults.STATUS,
        db_index=True
    )
    is_active = models.BooleanField(
        _('Is Active'),
        default=True,
        db_index=True
    )
    
    # === Limits (per plan) ===
    max_pages = models.IntegerField(
        _('Max Pages'),
        default=BusinessDefaults.MAX_PAGES,
        help_text=_('Maximum number of pages allowed')
    )
    max_storage_mb = models.IntegerField(
        _('Max Storage (MB)'),
        default=BusinessDefaults.MAX_STORAGE_MB,
        help_text=_('Maximum storage in megabytes')
    )
    max_users = models.IntegerField(
        _('Max Users'),
        default=BusinessDefaults.MAX_USERS,
        help_text=_('Maximum number of user accounts')
    )
    
    # === Denormalized counters (for performance) ===
    storage_used_bytes = models.BigIntegerField(
        _('Storage Used (bytes)'),
        default=0,
        help_text=_('Total storage used in bytes (denormalized counter)')
    )
    
    # === Configuration ===
    settings = models.JSONField(
        _('Settings'),
        default=dict,
        blank=True,
        help_text=_('General business settings')
    )
    
    seo_settings = models.JSONField(
        _('SEO Settings'),
        default=dict,
        blank=True,
        help_text=_('SEO configuration')
    )
    
    contact_info = models.JSONField(
        _('Contact Information'),
        default=dict,
        blank=True,
        help_text=_('Phone, email, address, social media')
    )
    
    # === Features ===
    features_enabled = models.JSONField(
        _('Enabled Features'),
        default=list,
        blank=True,
        help_text=_('List of enabled feature slugs')
    )
    
    # === Analytics ===
    analytics_enabled = models.BooleanField(
        _('Analytics Enabled'),
        default=True
    )
    
    # === Trial & Subscription ===
    trial_ends_at = models.DateTimeField(
        _('Trial Ends At'),
        null=True,
        blank=True
    )
    subscription_starts_at = models.DateTimeField(
        _('Subscription Starts At'),
        null=True,
        blank=True
    )
    subscription_ends_at = models.DateTimeField(
        _('Subscription Ends At'),
        null=True,
        blank=True
    )
    
    class Meta:
        db_table = 'businesses'
        verbose_name = _('Business')
        verbose_name_plural = _('Businesses')
        ordering = ['-created_at']
        indexes = [
            # slug y primary_domain ya tienen índices por unique=True
            # owner ya tiene índice por ForeignKey
            models.Index(fields=['status', 'is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Auto-generate slug if not provided
        if not self.slug:
            self.slug = self.generate_unique_slug()
        
        # Set primary domain if not provided
        if not self.primary_domain:
            site_domain = settings.MATTECH_SETTINGS.get('SITE_DOMAIN', 'mattech.com')
            self.primary_domain = f"{self.slug}.{site_domain}"
        
        # Handle race condition: retry if slug collision
        max_retries = RetryConfig.MAX_RETRIES
        for attempt in range(max_retries):
            try:
                super().save(*args, **kwargs)
                break
            except IntegrityError as e:
                if attempt == max_retries - 1:
                    raise
                if 'slug' in str(e).lower():
                    # Regenerate slug and retry
                    self.slug = self.generate_unique_slug()
                    if not self.primary_domain or self.primary_domain.startswith(self.slug):
                        site_domain = settings.MATTECH_SETTINGS.get('SITE_DOMAIN', 'mattech.com')
                        self.primary_domain = f"{self.slug}.{site_domain}"
                else:
                    raise
    
    def generate_unique_slug(self):
        """Generate unique slug from name with race condition handling"""
        base_slug = slugify(self.name)
        slug = base_slug
        counter = 1
        max_attempts = RetryConfig.MAX_SLUG_GENERATION_ATTEMPTS
        
        for _ in range(max_attempts):
            if not Business.objects.filter(slug=slug).exists():
                return slug
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        # Si después de 100 intentos no encontramos slug único, usar timestamp
        
        
        timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
        return f"{base_slug}-{timestamp}"
    
    @property
    def is_trial(self):
        """Check if business is in trial period"""
        return self.status == self.Status.TRIAL
    
    @property
    def is_paid(self):
        """Check if business has active paid subscription"""
        return self.status == self.Status.ACTIVE and self.subscription_starts_at is not None
    
    @property
    def is_suspended(self):
        """Check if business is suspended"""
        return self.status == self.Status.SUSPENDED or not self.is_active
    
    def get_storage_used_mb(self):
        """Get total storage used in MB (from denormalized counter)"""
        return StorageConverter.bytes_to_mb(self.storage_used_bytes)
    
    def update_storage_usage(self):
        """Recalculate and update storage usage from database"""
        total_bytes = MediaFile.objects.filter(
            business=self
        ).aggregate(total=Sum('size_bytes'))['total'] or 0
        
        self.storage_used_bytes = total_bytes
        self.save(update_fields=['storage_used_bytes'])
        return total_bytes
    
    def increment_storage(self, size_bytes):
        """Increment storage counter (called when file is uploaded)"""
        self.storage_used_bytes += size_bytes
        self.save(update_fields=['storage_used_bytes'])
    
    def decrement_storage(self, size_bytes):
        """Decrement storage counter (called when file is deleted)"""
        self.storage_used_bytes = max(0, self.storage_used_bytes - size_bytes)
        self.save(update_fields=['storage_used_bytes'])
    
    def get_storage_percentage(self):
        """Get storage usage percentage"""
        return StorageCalculator.calculate_percentage_used(
            self.storage_used_bytes,
            self.max_storage_mb
        )
    
    def has_storage_available(self, size_bytes):
        """Check if there's enough storage for new file"""
        return StorageCalculator.has_available_space(
            self.storage_used_bytes,
            size_bytes,
            self.max_storage_mb
        )
    
    def get_page_count(self):
        """Get current number of pages"""
        return self.page_set.filter(status='published').count()
    
    def can_create_page(self):
        """Check if can create more pages"""
        # Solo permitir si el negocio está activo o en trial
        if self.is_suspended or self.status == self.Status.CANCELLED:
            return False
        return self.get_page_count() < self.max_pages
    
    def get_user_count(self):
        """Get number of users with access"""
        return self.user_roles.filter(is_active=True).count()
    
    def can_add_user(self):
        """Check if can add more users"""
        # Solo permitir si el negocio está activo o en trial
        if self.is_suspended or self.status == self.Status.CANCELLED:
            return False
        return self.get_user_count() < self.max_users
    
    def get_absolute_url(self):
        """Get the public URL for this business"""
        return URLBuilder.build_domain_url(self.primary_domain)
    
    def invalidate_cache(self):
        """Invalidate all cache related to this business"""
        
        cache.delete(CacheKeys.business_by_slug(self.slug))
        cache.delete(CacheKeys.business_by_domain(self.primary_domain))
        cache.delete(CacheKeys.business_theme(str(self.uuid)))
        cache.delete(CacheKeys.theme_customization(str(self.uuid)))
        
        # Invalidate custom domains
        for domain in self.custom_domains:
            cache.delete(CacheKeys.business_by_domain(domain))
