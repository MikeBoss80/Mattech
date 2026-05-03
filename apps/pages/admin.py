from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Page, Section


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['title', 'business', 'slug', 'status', 'is_homepage', 'created_at']
    list_filter = ['status', 'is_homepage', 'created_at']
    list_editable = ['status', 'is_homepage']
    search_fields = ['title', 'slug', 'business__name']
    prepopulated_fields = {'slug': ('title',)}
    
    # Performance optimization
    list_select_related = ('business', 'og_image', 'published_by')
    autocomplete_fields = ['business', 'og_image', 'published_by']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['publish_pages', 'archive_pages', 'set_as_draft']
    
    def get_readonly_fields(self, request, obj=None):
        """Make slug readonly after creation"""
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:  # Editing existing object
            readonly.append('slug')
        return readonly
    
    @admin.action(description=_('Publish selected pages'))
    def publish_pages(self, request, queryset):
        """Publish pages"""
        from django.utils import timezone
        updated = queryset.update(
            status=Page.Status.PUBLISHED,
            published_at=timezone.now()
        )
        self.message_user(request, _(f'{updated} pages published.'))
    
    @admin.action(description=_('Archive selected pages'))
    def archive_pages(self, request, queryset):
        """Archive pages"""
        updated = queryset.update(status=Page.Status.ARCHIVED)
        self.message_user(request, _(f'{updated} pages archived.'))
    
    @admin.action(description=_('Set as draft'))
    def set_as_draft(self, request, queryset):
        """Set pages as draft"""
        updated = queryset.update(status=Page.Status.DRAFT)
        self.message_user(request, _(f'{updated} pages set as draft.'))


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['page', 'section_type', 'order', 'is_visible', 'created_at']
    list_filter = ['section_type', 'is_visible', 'created_at']
    list_editable = ['order', 'is_visible']
    search_fields = ['page__title', 'title']
    
    # Performance optimization
    list_select_related = ('business', 'page', 'background_image')
    autocomplete_fields = ['business', 'page', 'background_image']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['page', 'order']
