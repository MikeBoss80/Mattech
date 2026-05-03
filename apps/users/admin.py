from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserBusinessRole
from django.utils import timezone


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_active', 'is_staff', 'email_verified', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'email_verified', 'date_joined']
    list_editable = ['is_active', 'email_verified']
    
    # Performance optimization
    list_select_related = ('current_business',)
    autocomplete_fields = ['current_business']
    
    # Navigation
    date_hierarchy = 'date_joined'
    ordering = ['-date_joined']
    
    actions = ['verify_email', 'unverify_email', 'activate_users', 'deactivate_users']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Profile', {
            'fields': ('uuid', 'phone', 'avatar', 'bio')
        }),
        ('Preferences', {
            'fields': ('timezone', 'language', 'preferences')
        }),
        ('Multi-tenant', {
            'fields': ('current_business',)
        }),
        ('Verification', {
            'fields': ('email_verified', 'email_verified_at', 'last_login_ip')
        }),
    )
    
    readonly_fields = ['uuid', 'email_verified_at', 'last_login_ip']
    
    @admin.action(description=_('Verify email for selected users'))
    def verify_email(self, request, queryset):
        """Mark users as email verified"""
        updated = queryset.update(
            email_verified=True,
            email_verified_at=timezone.now()
        )
        self.message_user(request, _(f'{updated} users verified.'))
    
    @admin.action(description=_('Unverify email for selected users'))
    def unverify_email(self, request, queryset):
        """Mark users as email unverified"""
        updated = queryset.update(
            email_verified=False,
            email_verified_at=None
        )
        self.message_user(request, _(f'{updated} users unverified.'))
    
    @admin.action(description=_('Activate selected users'))
    def activate_users(self, request, queryset):
        """Activate users"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} users activated.'))
    
    @admin.action(description=_('Deactivate selected users'))
    def deactivate_users(self, request, queryset):
        """Deactivate users"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} users deactivated.'))


@admin.register(UserBusinessRole)
class UserBusinessRoleAdmin(admin.ModelAdmin):
    list_display = ['user', 'business', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    list_editable = ['role', 'is_active']
    search_fields = ['user__email', 'business__name']
    
    # Performance optimization
    list_select_related = ('user', 'business', 'invited_by')
    autocomplete_fields = ['user', 'business', 'invited_by']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['promote_to_admin', 'demote_to_viewer', 'activate_roles', 'deactivate_roles']
    
    @admin.action(description=_('Promote to Admin'))
    def promote_to_admin(self, request, queryset):
        """Promote users to admin role"""
        updated = queryset.update(role=UserBusinessRole.Role.ADMIN)
        self.message_user(request, _(f'{updated} users promoted to admin.'))
    
    @admin.action(description=_('Demote to Viewer'))
    def demote_to_viewer(self, request, queryset):
        """Demote users to viewer role"""
        updated = queryset.update(role=UserBusinessRole.Role.VIEWER)
        self.message_user(request, _(f'{updated} users demoted to viewer.'))
    
    @admin.action(description=_('Activate selected roles'))
    def activate_roles(self, request, queryset):
        """Activate roles"""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} roles activated.'))
    
    @admin.action(description=_('Deactivate selected roles'))
    def deactivate_roles(self, request, queryset):
        """Deactivate roles"""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} roles deactivated.'))
