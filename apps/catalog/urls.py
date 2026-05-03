"""
Catalog URLs - Enrutamiento de vistas de catálogo para workspace.

Rutas:
- /app/catalog/ - Dashboard del catálogo
- /app/catalog/categories/ - Gestión de categorías
- /app/catalog/items/ - Gestión de productos/servicios
- /app/catalog/items/{id}/edit/ - Editar producto
- /app/catalog/items/{id}/delete/ - Eliminar producto
- /app/catalog/orders/ - Gestión de órdenes
- /app/catalog/orders/{id}/ - Detalle de orden
"""

from django.urls import path

from . import workspace_views

app_name = 'catalog'

urlpatterns = [
    # Dashboard
    path('', workspace_views.CatalogDashboardView.as_view(), name='dashboard'),
    
    # Categorías
    path('categories/', workspace_views.CategoryListView.as_view(), name='category_list'),
    path('categories/create/', workspace_views.CategoryCreateView.as_view(), name='category_create'),
    path('categories/<uuid:pk>/edit/', workspace_views.CategoryUpdateView.as_view(), name='category_edit'),
    path('categories/<uuid:pk>/delete/', workspace_views.CategoryDeleteView.as_view(), name='category_delete'),
    
    # Items (Productos/Servicios)
    path('items/', workspace_views.ItemListView.as_view(), name='item_list'),
    path('items/create/', workspace_views.ItemCreateView.as_view(), name='item_create'),
    path('items/<uuid:pk>/', workspace_views.ItemDetailView.as_view(), name='item_detail'),
    path('items/<uuid:pk>/edit/', workspace_views.ItemUpdateView.as_view(), name='item_edit'),
    path('items/<uuid:pk>/delete/', workspace_views.ItemDeleteView.as_view(), name='item_delete'),
    path('items/<uuid:pk>/duplicate/', workspace_views.ItemDuplicateView.as_view(), name='item_duplicate'),
    
    # Inventario
    path('inventory/', workspace_views.InventoryListView.as_view(), name='inventory_list'),
    path('inventory/<uuid:item_id>/add-movement/', workspace_views.InventoryMovementCreateView.as_view(), name='inventory_movement_create'),
    
    # Órdenes
    path('orders/', workspace_views.OrderListView.as_view(), name='order_list'),
    path('orders/create/', workspace_views.OrderCreateView.as_view(), name='order_create'),
    path('orders/<uuid:pk>/', workspace_views.OrderDetailView.as_view(), name='order_detail'),
    path('orders/<uuid:pk>/edit/', workspace_views.OrderUpdateView.as_view(), name='order_edit'),
    path('orders/<uuid:pk>/confirm/', workspace_views.OrderConfirmView.as_view(), name='order_confirm'),
    path('orders/<uuid:pk>/mark-paid/', workspace_views.OrderMarkPaidView.as_view(), name='order_mark_paid'),
    path('orders/<uuid:pk>/fulfill/', workspace_views.OrderFulfillView.as_view(), name='order_fulfill'),
    path('orders/<uuid:pk>/cancel/', workspace_views.OrderCancelView.as_view(), name='order_cancel'),
    path('orders/<uuid:pk>/delete/', workspace_views.OrderDeleteView.as_view(), name='order_delete'),
]
