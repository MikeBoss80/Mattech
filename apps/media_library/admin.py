from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import MediaFile, MediaFolder
from PIL import Image
from apps.core.storage_utils import StorageConverter

@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = ['filename', 'business', 'file_type', 'size_display', 'uploaded_by', 'created_at']
    list_filter = ['file_type', 'created_at']
    search_fields = ['filename', 'original_filename', 'title']
    
    # Performance optimization
    list_select_related = ('business', 'folder', 'uploaded_by')
    autocomplete_fields = ['business', 'folder', 'uploaded_by']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['recalculate_dimensions']
    
    @admin.display(description=_('Size'))
    def size_display(self, obj):
        """Display file size in human-readable format"""
        return StorageConverter.format_size(obj.size_bytes)
    
    @admin.action(description=_('Recalculate dimensions for images'))
    def recalculate_dimensions(self, request, queryset):
        """Recalculate width/height for image files"""
        
        image_files = queryset.filter(file_type=MediaFile.FileType.IMAGE)
        count = 0
        
        for media_file in image_files:
            try:
                with Image.open(media_file.file.path) as img:
                    media_file.width, media_file.height = img.size
                    media_file.save()
                    count += 1
            except Exception:
                pass
        
        self.message_user(request, _(f'Dimensions recalculated for {count} images.'))


@admin.register(MediaFolder)
class MediaFolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'business', 'parent', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'business__name']
    
    # Performance optimization
    list_select_related = ('business', 'parent')
    autocomplete_fields = ['business', 'parent']
    
    # Navigation
    date_hierarchy = 'created_at'
    ordering = ['business', 'name']
