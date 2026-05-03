"""
Tenant-Aware base models and managers
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TimeStampedModel


class TenantAwareManager(models.Manager):
    """
    Manager that automatically filters by current tenant
    """
    def get_queryset(self):
        # Note: This would need access to current request/tenant
        # For now, return all. Override in views/services
        return super().get_queryset()


class TenantAwareModel(TimeStampedModel):
    """
    Abstract model for all models that belong to a Business (tenant)
    All tenant-specific data should inherit from this
    """
    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='%(class)s_set',
        verbose_name=_('Business')
    )
    
    objects = TenantAwareManager()
    
    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['business']),
        ]
    
    def save(self, *args, **kwargs):
        # Additional validation can be added here
        super().save(*args, **kwargs)
