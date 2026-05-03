from django.contrib import admin
from .models import Lead

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('id','name', 'email', 'phone', 'business', 'scope', 'status', 'created_at')
    list_filter = ('scope', 'status', 'created_at')
    search_fields = ('name', 'email', 'phone', 'message')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('business',)
    ordering = ('-created_at',)