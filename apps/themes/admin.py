from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Theme, ThemeCustomization


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'version', 'is_premium', 'is_active', 'created_at']
    list_filter = ['is_premium', 'is_active', 'created_at']
    list_editable = ['is_active', 'is_premium']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['activate_themes', 'deactivate_themes', 'mark_as_premium']
    
    def get_readonly_fields(self, request, obj=None):
        """Make slug readonly after creation"""
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:  # Editing existing object
            readonly.append('slug')
        return readonly
    
    @admin.action(description=_('Activate selected themes'))
    def activate_themes(self, request, queryset):
        """Activate themes"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} themes activated.'))
    
    @admin.action(description=_('Deactivate selected themes'))
    def deactivate_themes(self, request, queryset):
        """Deactivate themes"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} themes deactivated.'))
    
    @admin.action(description=_('Mark as premium'))
    def mark_as_premium(self, request, queryset):
        """Mark themes as premium"""
        updated = queryset.update(is_premium=True)
        self.message_user(request, _(f'{updated} themes marked as premium.'))


@admin.register(ThemeCustomization)
class ThemeCustomizationAdmin(admin.ModelAdmin):
    list_display = ['business', 'theme', 'created_at', 'updated_at']
    list_filter = ['theme', 'created_at']
    search_fields = ['business__name', 'theme__name']
    
    # Performance optimization
    list_select_related = ('business', 'theme')
    autocomplete_fields = ['business', 'theme']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
