"""
Catalog forms - CRUD forms for products, services, inventory, and orders.

Objetivo:
- Formularios Django para crear/editar items (productos/servicios)
- Formularios para gestionar inventario
- Formularios para crear órdenes de venta
- Validación de datos antes de persistir en BD
- Asegurar aislamiento multi-tenant (cada negocio solo ve su data)
"""

from django import forms
from django.core.exceptions import ValidationError
from django.core.files.images import get_image_dimensions
from decimal import Decimal

from .models import (
    CatalogCategory,
    CatalogItem,
    InventoryMovement,
    SalesOrder,
    SalesOrderLine,
)


class CatalogCategoryForm(forms.ModelForm):
    """
    Form para crear/editar categorías de catálogo.
    """

    class Meta:
        model = CatalogCategory
        fields = ['name', 'description', 'is_active', 'sort_order']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Ej: Camisetas deportivas',
                'class': 'form-input'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Descripción de la categoría (opcional)',
                'rows': 3,
                'class': 'form-input'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-checkbox'
            }),
            'sort_order': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 0,
            }),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise ValidationError('El nombre de la categoría es requerido.')
        return name


class CatalogItemForm(forms.ModelForm):
    """
    Form para crear/editar items del catálogo (productos/servicios).
    
    Características:
    - Separación por tipo (producto/servicio)
    - Gestión de inventario (solo para productos)
    - Precios con validación
    - Imagen principal
    """

    # Field adicional para cargar imagen
    image = forms.ImageField(
        required=False,
        label='Imagen principal',
        help_text='Máximo 5MB. Formatos: JPG, PNG',
        widget=forms.FileInput(attrs={
            'accept': 'image/jpeg,image/png',
            'class': 'form-input'
        })
    )

    class Meta:
        model = CatalogItem
        fields = [
            'category',
            'item_type',
            'name',
            'sku',
            'short_description',
            'description',
            'price',
            'compare_at_price',
            'currency',
            'track_inventory',
            'stock_quantity',
            'low_stock_threshold',
            'is_featured',
            'status',
        ]
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-input'
            }),
            'item_type': forms.Select(attrs={
                'class': 'form-input',
                'onchange': 'handleItemTypeChange()'  # JS para habilitar/deshabilitar inventario
            }),
            'name': forms.TextInput(attrs={
                'placeholder': 'Ej: Camiseta Deportiva Azul XL',
                'class': 'form-input'
            }),
            'sku': forms.TextInput(attrs={
                'placeholder': 'Ej: SKU-2024-001',
                'class': 'form-input'
            }),
            'short_description': forms.TextInput(attrs={
                'placeholder': 'Descripción corta (280 caracteres máximo)',
                'class': 'form-input'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Descripción detallada del producto/servicio',
                'rows': 5,
                'class': 'form-input'
            }),
            'unit_price': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'class': 'form-input',
                'step': '0.01',
                'min': 0,
            }),
            'compare_at_price': forms.NumberInput(attrs={
                'placeholder': 'Precio original (opcional)',
                'class': 'form-input',
                'step': '0.01',
                'min': 0,
            }),
            'currency': forms.Select(attrs={
                'class': 'form-input'
            }),
            'track_inventory': forms.CheckboxInput(attrs={
                'class': 'form-checkbox',
                'onchange': 'toggleInventoryFields()'
            }),
            'stock_quantity': forms.NumberInput(attrs={
                'placeholder': '0',
                'class': 'form-input',
                'min': 0,
            }),
            'low_stock_threshold': forms.NumberInput(attrs={
                'placeholder': '0',
                'class': 'form-input',
                'min': 0,
                'help_text': 'Cantidad mínima antes de alertar'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-checkbox'
            }),
            'status': forms.Select(attrs={
                'class': 'form-input'
            }),
        }

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar categorías por negocio
        if business:
            self.fields['category'].queryset = CatalogCategory.objects.filter(
                business=business,
                is_active=True
            )
        else:
            self.fields['category'].queryset = CatalogCategory.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        item_type = cleaned_data.get('item_type')
        track_inventory = cleaned_data.get('track_inventory')
        price = cleaned_data.get('price')

        # Validación: servicios no pueden rastrear inventario
        if item_type == CatalogItem.ItemType.SERVICE and track_inventory:
            raise ValidationError(
                'Los servicios no pueden rastrear inventario.'
            )

        # Validación: precio debe ser positivo
        if price is not None and price < 0:
            raise ValidationError('El precio no puede ser negativo.')

        return cleaned_data

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # Validar tamaño (máximo 5MB)
            if image.size > 5 * 1024 * 1024:
                raise ValidationError('La imagen no debe exceder 5MB.')
            
            # Validar dimensiones
            try:
                width, height = get_image_dimensions(image)
                if width is None or height is None:
                    raise ValidationError('No se pudo determinar las dimensiones de la imagen.')
                if width < 100 or height < 100:
                    raise ValidationError('La imagen debe tener al menos 100x100 píxeles.')
            except Exception as e:
                raise ValidationError(f'Error validando imagen: {str(e)}')

        return image


class InventoryMovementForm(forms.ModelForm):
    """
    Form para registrar movimientos de inventario.
    
    Objetivo:
    - Registrar entrada/salida de stock
    - Ajustes por devolución, daño, etc.
    - Crear auditoría de cambios
    """

    class Meta:
        model = InventoryMovement
        fields = ['item', 'movement_type', 'quantity']
        widgets = {
            'item': forms.Select(attrs={
                'class': 'form-input'
            }),
            'movement_type': forms.Select(attrs={
                'class': 'form-input'
            }),
            'quantity': forms.NumberInput(attrs={
                'placeholder': '0',
                'class': 'form-input',
                'min': 1,
            }),
        }

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar items por negocio
        if business:
            self.fields['item'].queryset = CatalogItem.objects.filter(
                business=business,
                item_type=CatalogItem.ItemType.PRODUCT,
                track_inventory=True,
            )
        else:
            self.fields['item'].queryset = CatalogItem.objects.none()

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None and quantity <= 0:
            raise ValidationError('La cantidad debe ser mayor a 0.')
        return quantity


class SalesOrderForm(forms.ModelForm):
    """
    Form para crear órdenes de venta.
    
    Objetivo:
    - Crear nueva orden (status draft)
    - Capturar información del cliente
    - Calcular totales automáticamente en la vista
    """

    class Meta:
        model = SalesOrder
        fields = ['customer_name', 'customer_email', 'customer_phone', 'notes']
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'placeholder': 'Nombre del cliente',
                'class': 'form-input'
            }),
            'customer_email': forms.EmailInput(attrs={
                'placeholder': 'correo@cliente.com',
                'class': 'form-input'
            }),
            'customer_phone': forms.TextInput(attrs={
                'placeholder': '+57 300 000 0000',
                'class': 'form-input'
            }),
            'notes': forms.Textarea(attrs={
                'placeholder': 'Notas adicionales (opcional)',
                'rows': 3,
                'class': 'form-input'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        customer_name = cleaned_data.get('customer_name', '').strip()
        
        if not customer_name:
            raise ValidationError('El nombre del cliente es requerido.')
        
        return cleaned_data


class SalesOrderLineForm(forms.ModelForm):
    """
    Form para agregar líneas a una orden de venta.
    
    Objetivo:
    - Seleccionar item (snapshot automático)
    - Ingresar cantidad y precio unitario
    - Validar que tenga inventario disponible (si aplica)
    """

    class Meta:
        model = SalesOrderLine
        fields = ['item', 'quantity', 'unit_price']
        widgets = {
            'item': forms.Select(attrs={
                'class': 'form-input'
            }),
            'quantity': forms.NumberInput(attrs={
                'placeholder': '1',
                'class': 'form-input',
                'min': 1,
                'onchange': 'updateLineTotal()'
            }),
            'unit_price': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'class': 'form-input',
                'step': '0.01',
                'min': 0,
                'onchange': 'updateLineTotal()'
            }),
        }

    def __init__(self, *args, business=None, order=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar items por negocio y solo productos/servicios activos
        if business:
            self.fields['item'].queryset = CatalogItem.objects.filter(
                business=business,
                status=CatalogItem.Status.ACTIVE,
            )
        else:
            self.fields['item'].queryset = CatalogItem.objects.none()
        
        self.order = order

    def clean(self):
        cleaned_data = super().clean()
        item = cleaned_data.get('item')
        quantity = cleaned_data.get('quantity')

        if item and quantity:
            # Validar que tenga inventario si es producto con tracking
            if item.item_type == CatalogItem.ItemType.PRODUCT and item.track_inventory:
                if quantity > item.stock_quantity:
                    raise ValidationError(
                        f'Stock insuficiente. Disponible: {item.stock_quantity}'
                    )

        return cleaned_data


class SalesOrderStatusUpdateForm(forms.ModelForm):
    """
    Form para actualizar el estado de una orden.
    
    Objetivo:
    - Transitar entre estados (draft → confirmed → paid → fulfilled/cancelled)
    - Validar transiciones permitidas
    """

    class Meta:
        model = SalesOrder
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-input'
            })
        }

    def __init__(self, *args, current_status=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_status = current_status
        
        # Limitar opciones de estado según estado actual
        if current_status:
            valid_transitions = self._get_valid_transitions(current_status)
            choices = [
                (status, label)
                for status, label in SalesOrder.Status.choices
                if status in valid_transitions
            ]
            self.fields['status'].choices = choices

    @staticmethod
    def _get_valid_transitions(current_status):
        """
        Define transiciones permitidas entre estados.
        
        draft → confirmed, cancelled
        confirmed → paid, cancelled
        paid → fulfilled, cancelled
        fulfilled → (ninguno)
        cancelled → (ninguno)
        """
        transitions = {
            SalesOrder.Status.DRAFT: [
                SalesOrder.Status.CONFIRMED,
                SalesOrder.Status.CANCELLED,
            ],
            SalesOrder.Status.CONFIRMED: [
                SalesOrder.Status.PAID,
                SalesOrder.Status.CANCELLED,
            ],
            SalesOrder.Status.PAID: [
                SalesOrder.Status.FULFILLED,
                SalesOrder.Status.CANCELLED,
            ],
            SalesOrder.Status.FULFILLED: [],
            SalesOrder.Status.CANCELLED: [],
        }
        return transitions.get(current_status, [])
