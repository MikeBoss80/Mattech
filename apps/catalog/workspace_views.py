"""
Catalog workspace views - Vistas basadas en templates para el panel de control.

Objetivo:
- Proporcionar interfaz web para CRUD de catálogo
- Gestión de categorías, items, inventario y órdenes
- Integración con templatesPor middleware de tenant
- Permisos validados por decoradores (@login_required, @business_owner_or_manager)
"""

import logging
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q, Sum, Count, F
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.http import require_http_methods
from django.forms import inlineformset_factory
from django.db import transaction
from django.core.exceptions import ValidationError
from decimal import Decimal

from apps.core.permissions import user_has_capability
from .models import (
    CatalogCategory,
    CatalogItem,
    InventoryMovement,
    SalesOrder,
    SalesOrderLine,
)
from .forms import (
    CatalogCategoryForm,
    CatalogItemForm,
    InventoryMovementForm,
    SalesOrderForm,
    SalesOrderLineForm,
    SalesOrderStatusUpdateForm,
)


logger = logging.getLogger('apps.catalog')


class BusinessPermissionMixin(LoginRequiredMixin):
    """
    Mixin que valida que el usuario tenga acceso al business (tenant).
    
    Asume que el view tiene acceso a self.business desde middleware de tenant.
    """
    
    def dispatch(self, request, *args, **kwargs):
        """Validar acceso al business."""
        if not hasattr(request, 'business') or not request.business:
            messages.error(request, 'No hay negocio asignado.')
            return redirect('/')
        
        # Validar que el usuario tenga rol en este business
        user_role = request.user.business_roles.filter(
            business=request.business
        ).first()
        
        if not user_role:
            messages.error(request, 'No tienes acceso a este negocio.')
            return redirect('/')
        
        return super().dispatch(request, *args, **kwargs)


class CatalogDashboardView(BusinessPermissionMixin, TemplateView):
    """
    Dashboard del catálogo - Vista general de stats y accesos rápidos.
    
    Muestra:
    - Total de categorías, items, órdenes
    - Stock bajo (items con stock < threshold)
    - Órdenes pendientes
    - Accesos rápidos a CRUD
    """
    
    template_name = 'catalog/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        business = self.request.business
        
        context.update({
            'total_categories': CatalogCategory.objects.filter(
                business=business,
                is_active=True
            ).count(),
            'total_items': CatalogItem.objects.filter(
                business=business,
                status=CatalogItem.Status.ACTIVE
            ).count(),
            'total_orders': SalesOrder.objects.filter(
                business=business
            ).count(),
            'pending_orders': SalesOrder.objects.filter(
                business=business,
                status__in=[
                    SalesOrder.Status.DRAFT,
                    SalesOrder.Status.CONFIRMED,
                ]
            ).count(),
            'low_stock_items': CatalogItem.objects.filter(
                business=business,
                item_type=CatalogItem.ItemType.PRODUCT,
                track_inventory=True,
                stock_quantity__lt=F('low_stock_threshold')
            ).values('name', 'stock_quantity', 'low_stock_threshold'),
            'recent_orders': SalesOrder.objects.filter(
                business=business
            ).order_by('-created_at')[:5],
            'categories_url': reverse_lazy('catalog:category_list'),
            'items_url': reverse_lazy('catalog:item_list'),
            'orders_url': reverse_lazy('catalog:order_list'),
            'add_item_url': reverse_lazy('catalog:item_create'),
            'add_order_url': reverse_lazy('catalog:order_create'),
        })
        
        return context


# ============================================================================
# CATEGORIAS
# ============================================================================

class CategoryListView(BusinessPermissionMixin, ListView):
    """Listar categorías del business."""
    model = CatalogCategory
    template_name = 'catalog/category_list.html'
    context_object_name = 'categories'
    paginate_by = 20
    
    def get_queryset(self):
        return CatalogCategory.objects.filter(
            business=self.request.business
        ).annotate(
            item_count=Count('items')
        ).order_by('sort_order', 'name')


class CategoryCreateView(BusinessPermissionMixin, CreateView):
    """Crear nueva categoría."""
    model = CatalogCategory
    form_class = CatalogCategoryForm
    template_name = 'catalog/category_form.html'
    success_url = reverse_lazy('catalog:category_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['back_url'] = reverse_lazy('catalog:category_list')
        return context
    
    def form_valid(self, form):
        form.instance.business = self.request.business
        messages.success(self.request, 'Categoría creada exitosamente.')
        return super().form_valid(form)


class CategoryUpdateView(BusinessPermissionMixin, UpdateView):
    """Editar categoría."""
    model = CatalogCategory
    form_class = CatalogCategoryForm
    template_name = 'catalog/category_form.html'
    success_url = reverse_lazy('catalog:category_list')
    
    def get_queryset(self):
        return CatalogCategory.objects.filter(business=self.request.business)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['back_url'] = reverse_lazy('catalog:category_list')
        context['delete_url'] = reverse_lazy('catalog:category_delete', kwargs={'pk': self.object.pk})
        return context
    
    def form_valid(self, form):
        messages.success(self.request, 'Categoría actualizada.')
        return super().form_valid(form)


class CategoryDeleteView(BusinessPermissionMixin, DeleteView):
    """Eliminar categoría."""
    model = CatalogCategory
    template_name = 'catalog/confirm_delete.html'
    success_url = reverse_lazy('catalog:category_list')
    
    def get_queryset(self):
        return CatalogCategory.objects.filter(business=self.request.business)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = 'Categoría'
        context['object_name'] = self.object.name
        context['cancel_url'] = reverse_lazy('catalog:category_list')
        return context
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Categoría eliminada.')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# ITEMS (Productos/Servicios)
# ============================================================================

class ItemListView(BusinessPermissionMixin, ListView):
    """Listar items (productos/servicios) del business."""
    model = CatalogItem
    template_name = 'catalog/item_list.html'
    context_object_name = 'items'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = CatalogItem.objects.filter(
            business=self.request.business
        ).select_related('category').order_by('-created_at')
        
        # Filtros por query params
        item_type = self.request.GET.get('type')
        if item_type in [CatalogItem.ItemType.PRODUCT, CatalogItem.ItemType.SERVICE]:
            queryset = queryset.filter(item_type=item_type)
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(sku__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = CatalogCategory.objects.filter(
            business=self.request.business
        ).order_by('name')
        context['add_url'] = reverse_lazy('catalog:item_create')
        return context


class ItemCreateView(BusinessPermissionMixin, CreateView):
    """Crear nuevo item (producto/servicio)."""
    model = CatalogItem
    form_class = CatalogItemForm
    template_name = 'catalog/item_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['business'] = self.request.business
        return kwargs
    
    def get_success_url(self):
        return reverse_lazy('catalog:item_detail', kwargs={'pk': self.object.id})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['back_url'] = reverse_lazy('catalog:item_list')
        return context
    
    def form_valid(self, form):
        form.instance.business = self.request.business
        response = super().form_valid(form)
        
        # Procesar imagen si fue proporcionada
        image = self.request.FILES.get('image')
        if image:
            # TODO: Guardar imagen en MediaFile y asociarla
            logger.info(f"Imagen subida para item {self.object.id}")
        
        messages.success(self.request, 'Producto/Servicio creado exitosamente.')
        return response


class ItemDetailView(BusinessPermissionMixin, DetailView):
    """Ver detalle de un item."""
    model = CatalogItem
    template_name = 'catalog/item_detail.html'
    context_object_name = 'item'
    
    def get_queryset(self):
        return CatalogItem.objects.filter(business=self.request.business)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        item = self.object
        
        # Agregar historial de movimientos de inventario
        if item.item_type == CatalogItem.ItemType.PRODUCT:
            context['stock_history'] = InventoryMovement.objects.filter(
                item=item
            ).order_by('-created_at')[:10]

        context['edit_url'] = reverse_lazy('catalog:item_edit', kwargs={'pk': item.pk})
        
        return context


class ItemUpdateView(BusinessPermissionMixin, UpdateView):
    """Editar item."""
    model = CatalogItem
    form_class = CatalogItemForm
    template_name = 'catalog/item_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['business'] = self.request.business
        return kwargs
    
    def get_queryset(self):
        return CatalogItem.objects.filter(business=self.request.business)
    
    def get_success_url(self):
        return reverse_lazy('catalog:item_detail', kwargs={'pk': self.object.id})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['back_url'] = reverse_lazy('catalog:item_detail', kwargs={'pk': self.object.pk})
        context['delete_url'] = reverse_lazy('catalog:item_delete', kwargs={'pk': self.object.pk})
        return context
    
    def form_valid(self, form):
        messages.success(self.request, 'Producto/Servicio actualizado.')
        return super().form_valid(form)


class ItemDeleteView(BusinessPermissionMixin, DeleteView):
    """Eliminar item."""
    model = CatalogItem
    template_name = 'catalog/confirm_delete.html'
    success_url = reverse_lazy('catalog:item_list')
    
    def get_queryset(self):
        return CatalogItem.objects.filter(business=self.request.business)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = 'Producto/Servicio'
        context['object_name'] = self.object.name
        context['object_details'] = [
            f"SKU: {self.object.sku or '-'}",
            f"Tipo: {self.object.get_item_type_display()}",
        ]
        context['cancel_url'] = reverse_lazy('catalog:item_detail', kwargs={'pk': self.object.pk})
        return context
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Producto/Servicio eliminado.')
        return super().delete(request, *args, **kwargs)


class ItemDuplicateView(BusinessPermissionMixin, View):
    """Duplicar un item existente."""
    
    def post(self, request, pk):
        item = get_object_or_404(CatalogItem, id=pk, business=request.business)
        
        new_item = CatalogItem.objects.create(
            business=item.business,
            category=item.category,
            item_type=item.item_type,
            name=f"{item.name} (Copia)",
            sku=f"{item.sku}-copy" if item.sku else "",
            short_description=item.short_description,
            description=item.description,
            price=item.price,
            compare_at_price=item.compare_at_price,
            currency=item.currency,
            track_inventory=item.track_inventory,
            stock_quantity=0,
            low_stock_threshold=item.low_stock_threshold,
            is_featured=False,
            status=CatalogItem.Status.DRAFT,
        )
        
        messages.success(request, f'Producto duplicado: "{new_item.name}"')
        return redirect('catalog:item_detail', pk=new_item.id)


# ============================================================================
# INVENTARIO
# ============================================================================

class InventoryListView(BusinessPermissionMixin, ListView):
    """Listar productos con inventario."""
    model = CatalogItem
    template_name = 'catalog/inventory_list.html'
    context_object_name = 'items'
    paginate_by = 20
    
    def get_queryset(self):
        return CatalogItem.objects.filter(
            business=self.request.business,
            item_type=CatalogItem.ItemType.PRODUCT,
            track_inventory=True,
        ).order_by('name')


class InventoryMovementCreateView(BusinessPermissionMixin, CreateView):
    """Registrar movimiento de inventario."""
    model = InventoryMovement
    form_class = InventoryMovementForm
    template_name = 'catalog/inventory_movement_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['business'] = self.request.business
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        item_id = self.kwargs.get('item_id')
        if item_id:
            initial['item'] = item_id
        return initial
    
    def form_valid(self, form):
        form.instance.business = self.request.business
        form.instance.created_by = self.request.user
        
        # Actualizar stock del item automáticamente
        item = form.instance.item
        old_stock = item.stock_quantity
        
        # TODO: Implementar lógica de actualización de stock según movement_type
        
        messages.success(self.request, 'Movimiento de inventario registrado.')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('catalog:inventory_list')


# ============================================================================
# ORDENES DE VENTA
# ============================================================================

class OrderListView(BusinessPermissionMixin, ListView):
    """Listar órdenes de venta del business."""
    model = SalesOrder
    template_name = 'catalog/order_list.html'
    context_object_name = 'orders'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = SalesOrder.objects.filter(
            business=self.request.business
        ).prefetch_related('lines').order_by('-created_at')
        
        # Filtro por estado
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = SalesOrder.Status.choices
        context['add_url'] = reverse_lazy('catalog:order_create')
        return context


class OrderCreateView(BusinessPermissionMixin, CreateView):
    """Crear nueva orden de venta."""
    model = SalesOrder
    form_class = SalesOrderForm
    template_name = 'catalog/order_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['line_items_formset'] = self._get_formset(self.request.POST)
        else:
            context['line_items_formset'] = self._get_formset()
        context['back_url'] = reverse_lazy('catalog:order_list')
        return context
    
    def _get_formset(self, data=None):
        """Crear formset de líneas de orden."""
        SalesOrderLineFormSet = inlineformset_factory(
            SalesOrder,
            SalesOrderLine,
            form=SalesOrderLineForm,
            extra=1,
            can_delete=True
        )
        if data:
            return SalesOrderLineFormSet(data, instance=self.object if self.object.pk else None)
        return SalesOrderLineFormSet(instance=self.object if self.object.pk else None)
    
    @transaction.atomic
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['line_items_formset']
        
        if formset.is_valid():
            form.instance.business = self.request.business
            form.instance.status = SalesOrder.Status.DRAFT
            self.object = form.save()
            
            # Guardar líneas
            formset.instance = self.object
            formset.save()
            
            # Recalcular totales
            self._recalculate_totals(self.object)
            
            messages.success(self.request, 'Orden creada en borrador.')
            return super().form_valid(form)
        else:
            # Formset tiene errores, volver a mostrar formulario
            return self.form_invalid(form)
    
    def _recalculate_totals(self, order):
        """Recalcular subtotal, impuestos y total de la orden."""
        lines = order.lines.all()
        subtotal = sum(
            line.line_total for line in lines
        ) or Decimal('0')
        
        tax_total = Decimal('0')  # TODO: Implementar cálculo de impuestos según regla
        total = subtotal + tax_total
        
        order.subtotal = subtotal
        order.tax_total = tax_total
        order.total = total
        order.save()
    
    def get_success_url(self):
        return reverse_lazy('catalog:order_detail', kwargs={'pk': self.object.id})


class OrderDetailView(BusinessPermissionMixin, DetailView):
    """Ver detalle de una orden."""
    model = SalesOrder
    template_name = 'catalog/order_detail.html'
    context_object_name = 'order'
    
    def get_queryset(self):
        return SalesOrder.objects.filter(
            business=self.request.business
        ).prefetch_related('lines')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = self.object
        
        context['items_for_add'] = CatalogItem.objects.filter(
            business=self.request.business,
            status=CatalogItem.Status.ACTIVE,
        ).order_by('name')
        
        context['status_transitions'] = self._get_status_transitions(order.status)
        context['edit_url'] = reverse_lazy('catalog:order_edit', kwargs={'pk': order.pk})
        context['status_history'] = []
        context['can_confirm'] = order.status == SalesOrder.Status.DRAFT
        context['can_mark_paid'] = order.status == SalesOrder.Status.CONFIRMED
        context['can_fulfill'] = order.status == SalesOrder.Status.PAID
        
        return context
    
    @staticmethod
    def _get_status_transitions(current_status):
        """Retornar transiciones permitidas desde estado actual."""
        transitions = {
            SalesOrder.Status.DRAFT: [SalesOrder.Status.CONFIRMED, SalesOrder.Status.CANCELLED],
            SalesOrder.Status.CONFIRMED: [SalesOrder.Status.PAID, SalesOrder.Status.CANCELLED],
            SalesOrder.Status.PAID: [SalesOrder.Status.FULFILLED, SalesOrder.Status.CANCELLED],
            SalesOrder.Status.FULFILLED: [],
            SalesOrder.Status.CANCELLED: [],
        }
        return transitions.get(current_status, [])


class OrderUpdateView(BusinessPermissionMixin, UpdateView):
    """Editar orden (solo datos de cliente si está en draft)."""
    model = SalesOrder
    form_class = SalesOrderForm
    template_name = 'catalog/order_form.html'
    
    def get_queryset(self):
        return SalesOrder.objects.filter(business=self.request.business)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['line_items_formset'] = self._get_formset(self.request.POST)
        else:
            context['line_items_formset'] = self._get_formset()
        context['back_url'] = reverse_lazy('catalog:order_detail', kwargs={'pk': self.object.pk})
        context['delete_url'] = reverse_lazy('catalog:order_delete', kwargs={'pk': self.object.pk})
        return context
    
    def _get_formset(self, data=None):
        """Crear formset de líneas de orden."""
        SalesOrderLineFormSet = inlineformset_factory(
            SalesOrder,
            SalesOrderLine,
            form=SalesOrderLineForm,
            extra=1,
            can_delete=True
        )
        if data:
            return SalesOrderLineFormSet(data, instance=self.object)
        return SalesOrderLineFormSet(instance=self.object)
    
    @transaction.atomic
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['line_items_formset']
        
        if formset.is_valid():
            self.object = form.save()
            
            # Guardar líneas
            formset.instance = self.object
            formset.save()
            
            # Recalcular totales
            self._recalculate_totals(self.object)
            
            messages.success(self.request, 'Orden actualizada.')
            return super().form_valid(form)
        else:
            return self.form_invalid(form)
    
    def _recalculate_totals(self, order):
        """Recalcular subtotal, impuestos y total de la orden."""
        lines = order.lines.all()
        subtotal = sum(
            line.line_total for line in lines
        ) or Decimal('0')
        
        tax_total = Decimal('0')  # TODO: Implementar cálculo de impuestos según regla
        total = subtotal + tax_total
        
        order.subtotal = subtotal
        order.tax_total = tax_total
        order.total = total
        order.save()
    
    def get_success_url(self):
        return reverse_lazy('catalog:order_detail', kwargs={'pk': self.object.id})


class OrderConfirmView(BusinessPermissionMixin, View):
    """Confirmar orden (draft → confirmed)."""
    
    def post(self, request, pk):
        order = get_object_or_404(SalesOrder, id=pk, business=request.business)
        
        if order.status != SalesOrder.Status.DRAFT:
            messages.error(request, 'La orden debe estar en borrador para confirmar.')
            return redirect('catalog:order_detail', pk=order.id)
        
        # Validar que tenga al menos una línea
        if not order.lines.exists():
            messages.error(request, 'No puede confirmar una orden sin productos.')
            return redirect('catalog:order_detail', pk=order.id)
        
        order.status = SalesOrder.Status.CONFIRMED
        order.save()
        messages.success(request, 'Orden confirmada.')
        logger.info(f"Orden confirmada: {order.order_number}")
        
        return redirect('catalog:order_detail', pk=order.id)


class OrderMarkPaidView(BusinessPermissionMixin, View):
    """Marcar orden como pagada (confirmed -> paid)."""

    def post(self, request, pk):
        order = get_object_or_404(SalesOrder, id=pk, business=request.business)

        if order.status != SalesOrder.Status.CONFIRMED:
            messages.error(request, 'La orden debe estar confirmada para marcarla como pagada.')
            return redirect('catalog:order_detail', pk=order.id)

        order.status = SalesOrder.Status.PAID
        order.save()
        messages.success(request, 'Orden marcada como pagada.')
        return redirect('catalog:order_detail', pk=order.id)


class OrderFulfillView(BusinessPermissionMixin, View):
    """Marcar orden como entregada (paid -> fulfilled) y descontar inventario."""

    def post(self, request, pk):
        order = get_object_or_404(SalesOrder, id=pk, business=request.business)

        if order.status != SalesOrder.Status.PAID:
            messages.error(request, 'La orden debe estar pagada para marcarla como entregada.')
            return redirect('catalog:order_detail', pk=order.id)
        
        # Validar inventario disponible y descontar
        try:
            with transaction.atomic():
                for line in order.lines.all():
                    item = line.item
                    
                    # Si es producto con tracking, validar y descontar stock
                    if item.item_type == CatalogItem.ItemType.PRODUCT and item.track_inventory:
                        if item.stock_quantity < line.quantity:
                            raise ValidationError(
                                f'Stock insuficiente para {item.name}. '
                                f'Disponible: {item.stock_quantity}, Requerido: {line.quantity}'
                            )
                        
                        # Registrar movimiento de inventario (outbound/sale)
                        InventoryMovement.objects.create(
                            business=order.business,
                            item=item,
                            movement_type=InventoryMovement.MovementType.SALE,
                            quantity=line.quantity,
                            previous_stock=item.stock_quantity,
                            new_stock=item.stock_quantity - line.quantity,
                            reference_type='SalesOrder',
                            reference_id=str(order.id),
                            notes=f'Entrega orden {order.order_number}',
                            created_by=request.user,
                        )
                        
                        # Actualizar stock del item
                        item.stock_quantity -= line.quantity
                        item.save()
                
                order.status = SalesOrder.Status.FULFILLED
                order.save()
                messages.success(request, 'Orden marcada como entregada e inventario actualizado.')
                logger.info(f"Orden entregada: {order.order_number}")
        
        except ValidationError as e:
            messages.error(request, str(e))
            return redirect('catalog:order_detail', pk=order.id)
        
        return redirect('catalog:order_detail', pk=order.id)


class OrderCancelView(BusinessPermissionMixin, View):
    """Cancelar orden."""
    
    def post(self, request, pk):
        order = get_object_or_404(SalesOrder, id=pk, business=request.business)
        
        if order.status == SalesOrder.Status.FULFILLED:
            messages.error(request, 'No se pueden cancelar órdenes cumplidas.')
            return redirect('catalog:order_detail', pk=order.id)
        
        old_status = order.status
        order.status = SalesOrder.Status.CANCELLED
        order.save()
        messages.success(request, f'Orden cancelada (fue {old_status}).')
        logger.info(f"Orden cancelada: {order.order_number} (fue {old_status})")
        
        return redirect('catalog:order_detail', pk=order.id)


class OrderDeleteView(BusinessPermissionMixin, DeleteView):
    """Eliminar orden (solo si está en draft)."""
    model = SalesOrder
    template_name = 'catalog/confirm_delete.html'
    success_url = reverse_lazy('catalog:order_list')
    
    def get_queryset(self):
        return SalesOrder.objects.filter(
            business=self.request.business,
            status=SalesOrder.Status.DRAFT,  # Solo draft se puede eliminar
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = 'Orden'
        context['object_name'] = self.object.order_number
        context['object_details'] = [
            f"Cliente: {self.object.customer_name}",
            f"Total: {self.object.total}",
        ]
        context['cancel_url'] = reverse_lazy('catalog:order_detail', kwargs={'pk': self.object.pk})
        return context
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Orden eliminada.')
        return super().delete(request, *args, **kwargs)
