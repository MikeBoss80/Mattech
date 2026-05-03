from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Component, BusinessComponent, CustomFeature


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_premium', 'required_plan', 'is_active', 'created_at']
    list_filter = ['category', 'is_premium', 'required_plan', 'is_active', 'created_at']
    list_editable = ['is_active', 'is_premium']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['category', 'name']
    
    actions = ['activate_components', 'deactivate_components', 'mark_as_premium']
    
    def get_readonly_fields(self, request, obj=None):
        """Make slug readonly after creation"""
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:  # Editing existing object
            readonly.append('slug')
        return readonly
    
    @admin.action(description=_('Activate selected components'))
    def activate_components(self, request, queryset):
        """Activate components"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} components activated.'))
    
    @admin.action(description=_('Deactivate selected components'))
    def deactivate_components(self, request, queryset):
        """Deactivate components"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} components deactivated.'))
    
    @admin.action(description=_('Mark as premium'))
    def mark_as_premium(self, request, queryset):
        """Mark components as premium"""
        updated = queryset.update(is_premium=True)
        self.message_user(request, _(f'{updated} components marked as premium.'))


@admin.register(BusinessComponent)
class BusinessComponentAdmin(admin.ModelAdmin):
    list_display = ['business', 'component', 'is_active', 'order', 'created_at']
    list_filter = ['is_active', 'component__category', 'created_at']
    list_editable = ['is_active', 'order']
    search_fields = ['business__name', 'component__name']
    
    # Performance optimization
    list_select_related = ('business', 'component')
    autocomplete_fields = ['business', 'component']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['business', 'order']
    
    actions = ['activate_business_components', 'deactivate_business_components']
    
    @admin.action(description=_('Activate selected components'))
    def activate_business_components(self, request, queryset):
        """Activate business components"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} business components activated.'))
    
    @admin.action(description=_('Deactivate selected components'))
    def deactivate_business_components(self, request, queryset):
        """Deactivate business components"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} business components deactivated.'))


@admin.register(CustomFeature)
class CustomFeatureAdmin(admin.ModelAdmin):
    list_display = ['business', 'name', 'slug', 'is_active', 'created_by', 'created_at']
    list_filter = ['is_active', 'created_at']
    list_editable = ['is_active']
    search_fields = ['business__name', 'name', 'slug']
    
    # Performance optimization
    list_select_related = ('business', 'created_by')
    autocomplete_fields = ['business', 'created_by']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['activate_features', 'deactivate_features']
    
    def get_readonly_fields(self, request, obj=None):
        """Make slug readonly after creation"""
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:  # Editing existing object
            readonly.append('slug')
        return readonly
    
    @admin.action(description=_('Activate selected features'))
    def activate_features(self, request, queryset):
        """Activate custom features"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} custom features activated.'))
    
    @admin.action(description=_('Deactivate selected features'))
    def deactivate_features(self, request, queryset):
        """Deactivate custom features"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} custom features deactivated.'))
