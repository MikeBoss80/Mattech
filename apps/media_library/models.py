"""
Media Library models
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.tenants.models import TenantAwareModel
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

class MediaFile(TenantAwareModel, BaseModel):
    """
    Uploaded media file (images, videos, documents)
    """
    
    class FileType(models.TextChoices):
        IMAGE = 'image', _('Image')
        VIDEO = 'video', _('Video')
        DOCUMENT = 'document', _('Document')
        AUDIO = 'audio', _('Audio')
        OTHER = 'other', _('Other')
    
    # File
    file = models.FileField(_('File'), upload_to='uploads/%Y/%m/')
    filename = models.CharField(_('Filename'), max_length=255)
    original_filename = models.CharField(_('Original Filename'), max_length=255)
    
    # Type
    file_type = models.CharField(
        _('File Type'),
        max_length=20,
        choices=FileType.choices
    )
    mime_type = models.CharField(_('MIME Type'), max_length=100)
    extension = models.CharField(_('Extension'), max_length=10)
    
    # Size
    size_bytes = models.BigIntegerField(_('Size (bytes)'))
    width = models.IntegerField(_('Width'), null=True, blank=True)
    height = models.IntegerField(_('Height'), null=True, blank=True)
    
    # Metadata
    title = models.CharField(_('Title'), max_length=255, blank=True)
    alt_text = models.CharField(_('Alt Text'), max_length=255, blank=True)
    description = models.TextField(_('Description'), blank=True)
    
    # Organization
    folder = models.ForeignKey(
        'MediaFolder',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='files',
        verbose_name=_('Folder')
    )
    tags = models.JSONField(_('Tags'), default=list, blank=True)
    
    # Usage tracking
    used_count = models.IntegerField(_('Used Count'), default=0)
    
    # Uploader
    uploaded_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Uploaded By')
    )
    
    class Meta:
        db_table = 'media_files'
        verbose_name = _('Media File')
        verbose_name_plural = _('Media Files')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['business', 'file_type']),
            models.Index(fields=['filename']),
        ]
    
    def __str__(self):
        return self.filename


class MediaFolder(TenantAwareModel):
    """
    Folder for organizing media files
    """
    name = models.CharField(_('Name'), max_length=255)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_('Parent Folder')
    )
    
    class Meta:
        db_table = 'media_folders'
        verbose_name = _('Media Folder')
        verbose_name_plural = _('Media Folders')
        unique_together = [('business', 'name', 'parent')]
        ordering = ['name']
    
    def __str__(self):
        return self.name


# === Signals para actualizar contador de storage ===



@receiver(post_save, sender=MediaFile)
def update_storage_on_create(sender, instance, created, **kwargs):
    """Increment storage counter when file is created"""
    if created and instance.business:
        instance.business.increment_storage(instance.size_bytes)


@receiver(post_delete, sender=MediaFile)
def update_storage_on_delete(sender, instance, **kwargs):
    """Decrement storage counter when file is deleted"""
    if instance.business:
        instance.business.decrement_storage(instance.size_bytes)
