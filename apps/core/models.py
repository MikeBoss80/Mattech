"""
Base Models for the entire application
All models should inherit from these base classes
"""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """
    Abstract base model with created_at and updated_at timestamps
    """
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """
    Abstract base model with UUID primary key
    """
    uuid = models.UUIDField(
        _('UUID'),
        default=uuid.uuid4,
        editable=False,
        unique=True,
        db_index=True
    )

    class Meta:
        abstract = True


class BaseModel(TimeStampedModel, UUIDModel):
    """
    Complete base model with UUID and timestamps
    Use this as the base for most models
    """
    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """
    Abstract model for soft deletion
    """
    is_deleted = models.BooleanField(
        _('Is deleted'),
        default=False,
        db_index=True
    )
    deleted_at = models.DateTimeField(
        _('Deleted at'),
        null=True,
        blank=True
    )

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        """Soft delete"""
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def hard_delete(self):
        """Permanent deletion"""
        super().delete()

    def restore(self):
        """Restore soft deleted object"""
        self.is_deleted = False
        self.deleted_at = None
        self.save()
