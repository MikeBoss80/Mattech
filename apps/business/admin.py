"""
Admin configuration for the Business model.

This admin class provides a comprehensive interface for managing businesses
inside the Django Admin panel.

Main features implemented:
- Optimized query performance to avoid N+1 queries
- Informative list displays with visual indicators
- Bulk actions for business lifecycle management
- Configurable constants to avoid hardcoded values
- Conditional cache invalidation
- Clear field organization using fieldsets
"""

from datetime import timedelta

from django.contrib import admin
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from apps.core.storage_utils import StorageConverter, StorageCalculator
from .models import Business
from apps.core.constants import (
    StorageThresholds,
    AdminUIColors,
    AdminUIConfig,
    BusinessDefaults
)


# ==========================================================
# BUSINESS ADMIN
# ==========================================================

@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    """
    Django Admin interface for managing Business entities.

    This class allows administrators to:
    - View and search businesses efficiently
    - Monitor resource usage
    - Manage subscriptions and trial periods
    - Perform bulk actions (activate, suspend, extend trials)
    - Maintain system cache consistency when relevant fields change
    """

    # ======================================================
    # LIST VIEW CONFIGURATION
    # ======================================================

    # Fields displayed in the admin list view
    list_display = (
        "name",
        "slug",
        "owner",
        "plan",
        "status",
        "is_active",
        "storage_usage_display",
        "pages_count_display",
        "created_at",
    )

    # Filters available on the right sidebar
    list_filter = (
        "status",
        "plan",
        "is_active",
        "created_at",
    )

    # Allows editing of specific fields directly from the list view
    list_editable = (
        "is_active",
    )

    # Searchable fields in the admin search bar
    search_fields = (
        "name",
        "slug",
        "primary_domain",
        "owner__email",
    )

    # Default ordering
    ordering = ("-created_at",)

    # Adds navigation by date hierarchy
    date_hierarchy = "created_at"

    # Pagination size
    list_per_page = AdminUIConfig.DEFAULT_LIST_PER_PAGE

    # Display placeholder for empty values
    empty_value_display = AdminUIConfig.EMPTY_VALUE_DISPLAY

    # ======================================================
    # PERFORMANCE OPTIMIZATION
    # ======================================================

    # Avoids extra queries for related objects
    list_select_related = ("owner", "theme")

    # Enables autocomplete widgets for large relations
    autocomplete_fields = ("owner", "theme")

    # ======================================================
    # READONLY FIELDS
    # ======================================================

    readonly_fields = (
        "uuid",
        "created_at",
        "updated_at",
    )

    # ======================================================
    # ADMIN ACTIONS
    # ======================================================

    actions = (
        "activate_businesses",
        "suspend_businesses",
        "extend_trial",
    )

    # ======================================================
    # FIELD ORGANIZATION
    # ======================================================

    fieldsets = (
        (_("Basic Information"), {
            "fields": (
                "uuid",
                "name",
                "slug",
                "description",
                "logo",
            )
        }),

        (_("Domains"), {
            "fields": (
                "primary_domain",
                "custom_domains",
            )
        }),

        (_("Ownership"), {
            "fields": (
                "owner",
            )
        }),

        (_("Theme & Appearance"), {
            "fields": (
                "theme",
            )
        }),

        (_("Plan & Billing"), {
            "fields": (
                "plan",
                "trial_ends_at",
                "subscription_starts_at",
                "subscription_ends_at",
            )
        }),

        (_("Status"), {
            "fields": (
                "status",
                "is_active",
            )
        }),

        (_("Limits"), {
            "fields": (
                "max_pages",
                "max_storage_mb",
                "max_users",
            )
        }),

        (_("Configuration"), {
            "fields": (
                "settings",
                "seo_settings",
                "contact_info",
                "features_enabled",
            ),
            "classes": ("collapse",),
        }),

        (_("Analytics"), {
            "fields": (
                "analytics_enabled",
            )
        }),

        (_("Timestamps"), {
            "fields": (
                "created_at",
                "updated_at",
            ),
            "classes": ("collapse",),
        }),
    )

    # ======================================================
    # QUERY OPTIMIZATION
    # ======================================================

    def get_queryset(self, request):
        """
        Optimizes the queryset used in the admin list view.

        The method annotates the number of published pages for each business
        to prevent N+1 queries when displaying page counts.
        """

        qs = super().get_queryset(request)

        return qs.annotate(
            published_pages_count=Count(
                "page",
                filter=Q(page__status="published"),
                distinct=True,
            )
        )

    # ======================================================
    # DYNAMIC READONLY FIELDS
    # ======================================================

    def get_readonly_fields(self, request, obj=None):
        """
        Makes the slug field readonly after creation.

        This prevents accidental changes that could break URLs
        or external references.
        """

        readonly = list(super().get_readonly_fields(request, obj))

        if obj:
            readonly.append("slug")

        return readonly

    # ======================================================
    # HELPER METHODS
    # ======================================================

    def _get_usage_color(self, percentage):
        """
        Returns a color based on storage usage percentage.

        This method centralizes the logic used to visually
        represent storage usage.
        """

        if percentage >= StorageThresholds.CRITICAL_PERCENTAGE:
            return AdminUIColors.CRITICAL

        if percentage >= StorageThresholds.WARNING_PERCENTAGE:
            return AdminUIColors.WARN

        return AdminUIColors.OK

    # ======================================================
    # DISPLAY METHODS
    # ======================================================

    @admin.display(description=_("Storage Usage"))
    def storage_usage_display(self, obj):
        """
        Displays storage usage in megabytes and percentage.

        The method uses the denormalized storage_used_bytes field
        to avoid additional database queries.
        """

        used_mb = StorageConverter.bytes_to_mb(obj.storage_used_bytes)

        max_storage = obj.max_storage_mb or 1
        percentage = StorageCalculator.calculate_percentage_used(
            obj.storage_used_bytes,
            max_storage
        )

        color = self._get_usage_color(percentage)

        return format_html(
            '<span style="color:{};">{:.2f} MB ({:.1f}%)</span>',
            color,
            used_mb,
            percentage,
        )

    @admin.display(description=_("Pages"))
    def pages_count_display(self, obj):
        """
        Displays the number of published pages relative to the allowed limit.

        The value uses the annotated queryset field to avoid
        additional database queries.
        """

        count = getattr(obj, "published_pages_count", 0)
        max_pages = obj.max_pages or 0

        color = AdminUIColors.CRITICAL if count >= max_pages else AdminUIColors.OK

        return format_html(
            '<span style="color:{};">{} / {}</span>',
            color,
            count,
            max_pages,
        )

    # ======================================================
    # ADMIN ACTIONS
    # ======================================================

    @admin.action(description=_("Activate selected businesses"))
    def activate_businesses(self, request, queryset):
        """
        Bulk action that activates selected businesses.
        """

        ids = list(queryset.values_list("id", flat=True))

        updated = queryset.update(
            status=Business.Status.ACTIVE,
            is_active=True,
        )

        for business in Business.objects.filter(id__in=ids):
            business.invalidate_cache()

        self.message_user(
            request,
            _("%d businesses activated.") % updated
        )

    @admin.action(description=_("Suspend selected businesses"))
    def suspend_businesses(self, request, queryset):
        """
        Bulk action that suspends selected businesses.
        """

        ids = list(queryset.values_list("id", flat=True))

        updated = queryset.update(
            status=Business.Status.SUSPENDED,
            is_active=False,
        )

        for business in Business.objects.filter(id__in=ids):
            business.invalidate_cache()

        self.message_user(
            request,
            _("%d businesses suspended.") % updated
        )

    @admin.action(description=_(f"Extend trial by {BusinessDefaults.TRIAL_EXTENSION_DAYS} days"))
    def extend_trial(self, request, queryset):
        """
        Extends the trial period for businesses currently in trial status.
        """

        trial_businesses = queryset.filter(
            status=Business.Status.TRIAL
        )

        count = 0

        for business in trial_businesses:

            if business.trial_ends_at:
                business.trial_ends_at += timedelta(days=BusinessDefaults.TRIAL_EXTENSION_DAYS)
            else:
                business.trial_ends_at = timezone.now() + timedelta(days=BusinessDefaults.TRIAL_EXTENSION_DAYS)

            business.save()
            business.invalidate_cache()

            count += 1

        self.message_user(
            request,
            _("Trial extended for %d businesses.") % count
        )

    # ======================================================
    # SAVE HOOK
    # ======================================================

    def save_model(self, request, obj, form, change):
        """
        Overrides the save operation to invalidate cache only when
        relevant fields change.
        """

        should_invalidate_cache = False

        if change:

            cache_sensitive_fields = {
                "slug",
                "primary_domain",
                "custom_domains",
                "theme",
                "status",
                "is_active",
            }

            if cache_sensitive_fields.intersection(form.changed_data):
                should_invalidate_cache = True

        else:
            should_invalidate_cache = True

        super().save_model(request, obj, form, change)

        if should_invalidate_cache:
            obj.invalidate_cache()