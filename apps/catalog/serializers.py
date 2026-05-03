"""
Catalog serializers - DRF serializers for API endpoints.

Objetivo:
- Serializar models a JSON para API
- Validaciones de negocio en nivel de serializer
- Manejo de relaciones y nested data
- Aislamiento multi-tenant (validar business_id)
"""

from rest_framework import serializers
from decimal import Decimal

from .models import (
    CatalogCategory,
    CatalogItem,
    InventoryMovement,
    SalesOrder,
    SalesOrderLine,
)
from apps.media_library.models import MediaFile


class CatalogCategorySerializer(serializers.ModelSerializer):
    """Serializer para CatalogCategory."""
    
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = CatalogCategory
        fields = [
            'id',
            'business',
            'name',
            'slug',
            'description',
            'is_active',
            'sort_order',
            'items_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_items_count(self, obj):
        """Retorna cantidad de items activos en la categoría."""
        return obj.items.filter(status=CatalogItem.Status.ACTIVE).count()


class CatalogItemSerializer(serializers.ModelSerializer):
    """Serializer para CatalogItem."""
    
    category_name = serializers.CharField(
        source='category.name',
        read_only=True
    )
    item_type_display = serializers.CharField(
        source='get_item_type_display',
        read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    discount_percentage = serializers.SerializerMethodField()
    has_discount = serializers.SerializerMethodField()

    class Meta:
        model = CatalogItem
        fields = [
            'id',
            'business',
            'category',
            'category_name',
            'item_type',
            'item_type_display',
            'status',
            'status_display',
            'name',
            'slug',
            'sku',
            'short_description',
            'description',
            'price',
            'compare_at_price',
            'currency',
            'discount_percentage',
            'has_discount',
            'track_inventory',
            'stock_quantity',
            'low_stock_threshold',
            'is_featured',
            'metadata',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_discount_percentage(self, obj):
        """Calcula porcentaje de descuento si hay compare_at_price."""
        if obj.compare_at_price and obj.compare_at_price > 0:
            discount = (obj.compare_at_price - obj.price) / obj.compare_at_price * 100
            return round(discount, 2)
        return 0

    def get_has_discount(self, obj):
        """Indica si el item tiene descuento."""
        return obj.compare_at_price and obj.compare_at_price > obj.price

    def validate_track_inventory(self, value):
        """Servicios no pueden rastrear inventario."""
        if self.instance:
            item_type = self.instance.item_type
        else:
            item_type = self.initial_data.get('item_type')
        
        if value and item_type == CatalogItem.ItemType.SERVICE:
            raise serializers.ValidationError(
                'Los servicios no pueden rastrear inventario.'
            )
        return value


class InventoryMovementSerializer(serializers.ModelSerializer):
    """Serializer para InventoryMovement."""
    
    item_name = serializers.CharField(
        source='item.name',
        read_only=True
    )
    movement_type_display = serializers.CharField(
        source='get_movement_type_display',
        read_only=True
    )

    class Meta:
        model = InventoryMovement
        fields = [
            'id',
            'business',
            'item',
            'item_name',
            'movement_type',
            'movement_type_display',
            'quantity',
            'previous_stock',
            'new_stock',
            'notes',
            'created_by',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'previous_stock',
            'new_stock',
            'created_by',
            'created_at',
        ]


class SalesOrderLineListSerializer(serializers.ModelSerializer):
    """Serializer para líneas de orden (read-only)."""
    
    item_name = serializers.CharField(
        source='item_name_snapshot',
        read_only=True
    )
    sku = serializers.CharField(
        source='sku_snapshot',
        read_only=True
    )

    class Meta:
        model = SalesOrderLine
        fields = [
            'id',
            'order',
            'item',
            'item_name',
            'sku',
            'quantity',
            'unit_price',
            'line_total',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'item_name',
            'sku',
            'line_total',
            'created_at',
        ]


class SalesOrderLineCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear/editar líneas de orden."""

    class Meta:
        model = SalesOrderLine
        fields = ['item', 'quantity', 'unit_price']

    def validate(self, data):
        """Validar cantidad de inventario disponible."""
        item = data.get('item')
        quantity = data.get('quantity')

        if item and quantity:
            if item.item_type == CatalogItem.ItemType.PRODUCT and item.track_inventory:
                if quantity > item.stock_quantity:
                    raise serializers.ValidationError(
                        f'Stock insuficiente. Disponible: {item.stock_quantity}'
                    )

        return data


class SalesOrderSerializer(serializers.ModelSerializer):
    """Serializer para SalesOrder (list)."""
    
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    line_count = serializers.SerializerMethodField()

    class Meta:
        model = SalesOrder
        fields = [
            'id',
            'business',
            'order_number',
            'status',
            'status_display',
            'customer_name',
            'customer_email',
            'customer_phone',
            'subtotal',
            'tax_amount',
            'total_amount',
            'line_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'order_number',
            'subtotal',
            'tax_amount',
            'total_amount',
            'created_at',
            'updated_at',
        ]

    def get_line_count(self, obj):
        """Retorna cantidad de líneas en la orden."""
        return obj.lines.count()


class SalesOrderDetailSerializer(serializers.ModelSerializer):
    """Serializer para SalesOrder (detail con líneas)."""
    
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    lines = SalesOrderLineListSerializer(
        many=True,
        read_only=True,
        source='ordered_lines'
    )

    class Meta:
        model = SalesOrder
        fields = [
            'id',
            'business',
            'order_number',
            'status',
            'status_display',
            'customer_name',
            'customer_email',
            'customer_phone',
            'subtotal',
            'tax_amount',
            'tax_percentage',
            'total_amount',
            'notes',
            'lines',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'order_number',
            'subtotal',
            'tax_amount',
            'total_amount',
            'created_at',
            'updated_at',
        ]


class SalesOrderCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear órdenes de venta."""
    
    lines = SalesOrderLineCreateSerializer(
        many=True,
        required=False
    )

    class Meta:
        model = SalesOrder
        fields = [
            'customer_name',
            'customer_email',
            'customer_phone',
            'tax_percentage',
            'notes',
            'lines',
        ]

    def validate_customer_name(self, value):
        """Validar que nombre no esté vacío."""
        if not value or not value.strip():
            raise serializers.ValidationError('Nombre de cliente requerido.')
        return value

    def create(self, validated_data):
        """Crear orden y sus líneas."""
        lines_data = validated_data.pop('lines', [])
        order = SalesOrder.objects.create(**validated_data)
        
        for line_data in lines_data:
            SalesOrderLine.objects.create(order=order, **line_data)
        
        return order
