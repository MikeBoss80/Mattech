

"""
API v1 endpoints

Catalog endpoints:
- /api/v1/catalog/categories/
- /api/v1/catalog/items/
- /api/v1/catalog/inventory-movements/
- /api/v1/catalog/orders/
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from apps.catalog.views import (
    CatalogCategoryViewSet,
    CatalogItemViewSet,
    InventoryMovementViewSet,
    SalesOrderViewSet,
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'catalog/categories', CatalogCategoryViewSet, basename='catalog-category')
router.register(r'catalog/items', CatalogItemViewSet, basename='catalog-item')
router.register(r'catalog/inventory-movements', InventoryMovementViewSet, basename='inventory-movement')
router.register(r'catalog/orders', SalesOrderViewSet, basename='sales-order')

app_name = "api_v1"

urlpatterns = [
    # Health check
    path("health/", lambda request: None, name="health"),
    
    # Catalog API (ViewSets)
    path("", include(router.urls)),
]