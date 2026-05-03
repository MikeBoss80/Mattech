"""
Catalog API views - DRF viewsets for CRUD operations.

Objetivo:
- Endpoints REST para CRUD de catálogo
- Filtrado por business (tenant)
- Permisos que validen que el usuario tenga acceso al negocio
- Paginación y búsqueda
- Gestión de inventario y órdenes
"""

import logging
from django.db.models import Q, Sum, F
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.core.permissions import IsBusinessOwnerOrManager
from .models import (
    CatalogCategory,
    CatalogItem,
    InventoryMovement,
    SalesOrder,
    SalesOrderLine,
)
from .serializers import (
    CatalogCategorySerializer,
    CatalogItemSerializer,
    InventoryMovementSerializer,
    SalesOrderSerializer,
    SalesOrderDetailSerializer,
    SalesOrderCreateSerializer,
)


logger = logging.getLogger('apps.catalog')


class CatalogCategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CatalogCategory.
    
    Permisos:
    - GET: Owner o Manager del business
    - POST/PUT/DELETE: Solo Owner del business
    
    Endpoints:
    - GET /api/v1/catalog/categories/ - Listar categorías del negocio
    - POST /api/v1/catalog/categories/ - Crear nueva categoría
    - GET /api/v1/catalog/categories/{id}/ - Detalle de categoría
    - PUT /api/v1/catalog/categories/{id}/ - Editar categoría
    - DELETE /api/v1/catalog/categories/{id}/ - Eliminar categoría
    """
    
    serializer_class = CatalogCategorySerializer
    permission_classes = [IsAuthenticated, IsBusinessOwnerOrManager]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['sort_order', 'name', 'created_at']
    ordering = ['sort_order', 'name']

    def get_queryset(self):
        """Retornar solo categorías del business del usuario."""
        return CatalogCategory.objects.filter(
            business=self.request.user.current_business
        )

    def perform_create(self, serializer):
        """Asignar automáticamente el business del usuario."""
        serializer.save(business=self.request.user.current_business)

    def perform_update(self, serializer):
        """Validar que solo se actualice el negocio correcto."""
        if serializer.instance.business != self.request.user.current_business:
            raise PermissionError('No tienes permiso para editar esta categoría.')
        serializer.save()


class CatalogItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CatalogItem (Productos/Servicios).
    
    Permisos:
    - GET: Owner o Manager del business
    - POST/PUT/DELETE: Solo Owner del business
    
    Endpoints:
    - GET /api/v1/catalog/items/ - Listar items del negocio
    - POST /api/v1/catalog/items/ - Crear nuevo item
    - GET /api/v1/catalog/items/{id}/ - Detalle de item
    - PUT /api/v1/catalog/items/{id}/ - Editar item
    - DELETE /api/v1/catalog/items/{id}/ - Eliminar item
    - POST /api/v1/catalog/items/{id}/duplicate/ - Duplicar item
    - GET /api/v1/catalog/items/{id}/stock-history/ - Historial de inventario
    """
    
    serializer_class = CatalogItemSerializer
    permission_classes = [IsAuthenticated, IsBusinessOwnerOrManager]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'sku', 'description', 'short_description']
    ordering_fields = ['name', 'price', 'stock_quantity', 'is_featured', 'created_at']
    ordering = ['-is_featured', 'name']

    def get_queryset(self):
        """Retornar solo items del business del usuario."""
        queryset = CatalogItem.objects.filter(
            business=self.request.user.current_business
        )
        
        # Filtros opcionales por query params
        item_type = self.request.query_params.get('item_type')
        if item_type in [CatalogItem.ItemType.PRODUCT, CatalogItem.ItemType.SERVICE]:
            queryset = queryset.filter(item_type=item_type)
        
        status_filter = self.request.query_params.get('status')
        if status_filter in [s[0] for s in CatalogItem.Status.choices]:
            queryset = queryset.filter(status=status_filter)
        
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        featured_only = self.request.query_params.get('featured')
        if featured_only in ['true', '1']:
            queryset = queryset.filter(is_featured=True)
        
        return queryset

    def perform_create(self, serializer):
        """Asignar automáticamente el business del usuario."""
        serializer.save(business=self.request.user.current_business)

    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """
        Duplicar un item existente.
        
        Endpoint: POST /api/v1/catalog/items/{id}/duplicate/
        """
        item = self.get_object()
        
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
            stock_quantity=item.stock_quantity,
            low_stock_threshold=item.low_stock_threshold,
            is_featured=False,  # No duplicar featured status
            status=CatalogItem.Status.DRAFT,  # Nuevo item en draft
        )
        
        logger.info(
            f"Item duplicado: {item.id} → {new_item.id} "
            f"por usuario {request.user.id}"
        )
        
        return Response(
            CatalogItemSerializer(new_item).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['get'])
    def stock_history(self, request, pk=None):
        """
        Retornar historial de movimientos de inventario para un item.
        
        Endpoint: GET /api/v1/catalog/items/{id}/stock-history/
        """
        item = self.get_object()
        movements = InventoryMovement.objects.filter(
            item=item
        ).order_by('-created_at')
        
        serializer = InventoryMovementSerializer(movements, many=True)
        return Response(serializer.data)


class InventoryMovementViewSet(viewsets.ModelViewSet):
    """
    ViewSet para InventoryMovement (Auditoría de inventario).
    
    Permisos:
    - GET: Owner o Manager del business
    - POST: Owner o Manager del business
    - PUT/DELETE: No permitidas (historial inmutable)
    
    Endpoint:
    - GET /api/v1/catalog/inventory-movements/ - Listar movimientos
    - POST /api/v1/catalog/inventory-movements/ - Registrar movimiento
    - GET /api/v1/catalog/inventory-movements/{id}/ - Detalle
    """
    
    serializer_class = InventoryMovementSerializer
    permission_classes = [IsAuthenticated, IsBusinessOwnerOrManager]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'item']
    ordering = ['-created_at']
    http_method_names = ['get', 'post', 'head', 'options']  # No PUT ni DELETE

    def get_queryset(self):
        """Retornar solo movimientos del business del usuario."""
        return InventoryMovement.objects.filter(
            business=self.request.user.current_business
        )

    def perform_create(self, serializer):
        """
        Registrar movimiento y actualizar stock del item automáticamente.
        """
        
        business = self.request.user.current_business
        item = serializer.validated_data.get('item')
        
        # Validar que el item pertenece al negocio
        if item.business != business:
            raise PermissionError(
                'No tienes permiso para este item.'
            )
        
        # Guardar movimiento
        serializer.save(
            business=business,
            created_by=self.request.user
        )


class SalesOrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet para SalesOrder (Órdenes de venta).
    
    Permisos:
    - GET: Owner o Manager del business
    - POST/PUT: Owner o Manager del business
    - DELETE: Solo Owner del business
    
    Endpoints:
    - GET /api/v1/catalog/orders/ - Listar órdenes del negocio
    - POST /api/v1/catalog/orders/ - Crear nueva orden
    - GET /api/v1/catalog/orders/{id}/ - Detalle de orden
    - PUT /api/v1/catalog/orders/{id}/ - Editar orden
    - DELETE /api/v1/catalog/orders/{id}/ - Eliminar orden
    - POST /api/v1/catalog/orders/{id}/confirm/ - Confirmar orden
    - POST /api/v1/catalog/orders/{id}/pay/ - Marcar como pagada
    - POST /api/v1/catalog/orders/{id}/fulfill/ - Marcar como cumplida
    - POST /api/v1/catalog/orders/{id}/cancel/ - Cancelar orden
    - POST /api/v1/catalog/orders/{id}/add-line/ - Agregar línea a orden
    - DELETE /api/v1/catalog/orders/{id}/lines/{line_id}/ - Eliminar línea
    """
    
    permission_classes = [IsAuthenticated, IsBusinessOwnerOrManager]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['order_number', 'customer_name', 'customer_email']
    ordering_fields = ['created_at', 'order_number', 'status', 'total_amount']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Usar diferentes serializers según acción."""
        if self.action == 'create':
            return SalesOrderCreateSerializer
        elif self.action == 'retrieve':
            return SalesOrderDetailSerializer
        return SalesOrderSerializer

    def get_queryset(self):
        """Retornar solo órdenes del business del usuario."""
        return SalesOrder.objects.filter(
            business=self.request.user.current_business
        ).prefetch_related('lines')

    def perform_create(self, serializer):
        """Asignar automáticamente el business del usuario."""
        serializer.save(business=self.request.user.current_business)

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirmar orden (draft → confirmed)."""
        order = self.get_object()
        if order.status != SalesOrder.Status.DRAFT:
            return Response(
                {'error': 'Solo órdenes en borrador pueden ser confirmadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        order.status = SalesOrder.Status.CONFIRMED
        order.save()
        logger.info(f"Orden confirmada: {order.order_number}")
        return Response(
            SalesOrderDetailSerializer(order).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        """Marcar como pagada (confirmed → paid)."""
        order = self.get_object()
        if order.status != SalesOrder.Status.CONFIRMED:
            return Response(
                {'error': 'Solo órdenes confirmadas pueden ser marcadas como pagadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        order.status = SalesOrder.Status.PAID
        order.save()
        logger.info(f"Orden pagada: {order.order_number}")
        return Response(
            SalesOrderDetailSerializer(order).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def fulfill(self, request, pk=None):
        """Marcar como cumplida (paid → fulfilled)."""
        order = self.get_object()
        if order.status != SalesOrder.Status.PAID:
            return Response(
                {'error': 'Solo órdenes pagadas pueden ser concretadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        order.status = SalesOrder.Status.FULFILLED
        order.save()
        logger.info(f"Orden cumplida: {order.order_number}")
        return Response(
            SalesOrderDetailSerializer(order).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancelar orden (cualquier estado → cancelled)."""
        order = self.get_object()
        if order.status == SalesOrder.Status.FULFILLED:
            return Response(
                {'error': 'No se pueden cancelar órdenes cumplidas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        old_status = order.status
        order.status = SalesOrder.Status.CANCELLED
        order.save()
        logger.info(
            f"Orden cancelada: {order.order_number} "
            f"(fue {old_status})"
        )
        return Response(
            SalesOrderDetailSerializer(order).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def add_line(self, request, pk=None):
        """
        Agregar línea a una orden.
        
        Body:
        {
            "item": <item_id>,
            "quantity": <int>,
            "unit_price": "<decimal>"
        }
        """
        order = self.get_object()
        
        # Solo se puede agregar líneas a órdenes en draft
        if order.status != SalesOrder.Status.DRAFT:
            return Response(
                {'error': 'Solo se pueden editar órdenes en borrador.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = SalesOrderLineCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            line = SalesOrderLine.objects.create(
                order=order,
                **serializer.validated_data
            )
            return Response(
                {'line': line.id, 'line_total': str(line.line_total)},
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['delete'])
    def remove_line(self, request, pk=None):
        """
        Eliminar línea de una orden.
        
        Endpoint: DELETE /api/v1/catalog/orders/{id}/lines/{line_id}/
        """
        order = self.get_object()
        line_id = self.request.query_params.get('line_id')
        
        if not line_id:
            return Response(
                {'error': 'line_id requerido en query params.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            line = SalesOrderLine.objects.get(id=line_id, order=order)
        except SalesOrderLine.DoesNotExist:
            return Response(
                {'error': 'Línea no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if order.status != SalesOrder.Status.DRAFT:
            return Response(
                {'error': 'Solo se pueden editar órdenes en draft.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        line.delete()
        return Response(
            {'success': 'Línea eliminada.'},
            status=status.HTTP_204_NO_CONTENT
        )
