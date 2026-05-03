from django.contrib import admin

from .models import (
    CatalogCategory,
    CatalogItem,
    InventoryMovement,
    SalesOrder,
    SalesOrderLine,
)


@admin.register(CatalogCategory)
class CatalogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'is_active', 'sort_order')
    list_filter = ('business', 'is_active')
    search_fields = ('name', 'slug', 'business__name')


@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'business', 'item_type', 'status', 'price', 'stock_quantity', 'is_featured')
    list_filter = ('business', 'item_type', 'status', 'is_featured', 'track_inventory')
    search_fields = ('name', 'slug', 'sku', 'business__name')


@admin.register(InventoryMovement)
class InventoryMovementAdmin(admin.ModelAdmin):
    list_display = ('item', 'business', 'movement_type', 'quantity', 'previous_stock', 'new_stock', 'created_at')
    list_filter = ('business', 'movement_type')
    search_fields = ('item__name', 'item__sku', 'reference_id', 'reference_type')


class SalesOrderLineInline(admin.TabularInline):
    model = SalesOrderLine
    extra = 0


@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'business', 'status', 'customer_name', 'total', 'created_at')
    list_filter = ('business', 'status')
    search_fields = ('order_number', 'customer_name', 'customer_email', 'business__name')
    inlines = [SalesOrderLineInline]
