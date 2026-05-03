"""Forms builder models (basic structure)"""
from django.db import models
from apps.tenants.models import TenantAwareModel


class Form(TenantAwareModel):
    """Dynamic form model"""
    title = models.CharField(max_length=255)
    slug = models.SlugField()
    
    class Meta:
        db_table = 'forms'
        unique_together = [('business', 'slug')]
