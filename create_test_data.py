"""
Script para crear datos de prueba para el flujo de órdenes.
Uso: python manage.py shell < create_test_data.py

Crear:
1. Business (tenant)
2. Usuario propietario
3. Categoría de catálogo
4. Items (producto y servicio)
5. Mostrar información para acceder
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth.models import User
from apps.tenants.models import Business
from apps.catalog.models import CatalogCategory, CatalogItem

print("=" * 60)
print("CREANDO DATOS DE PRUEBA")
print("=" * 60)

# 1. Crear usuario si no existe
user, created = User.objects.get_or_create(
    username='testuser',
    defaults={
        'email': 'test@example.com',
        'first_name': 'Test',
        'last_name': 'User',
        'is_staff': True,
    }
)
if created:
    user.set_password('testpass123')
    user.save()
    print(f"✅ Usuario creado: {user.username}")
else:
    print(f"✓ Usuario existe: {user.username}")

# 2. Crear Business (tenant)
business, created = Business.objects.get_or_create(
    subdomain='test',
    defaults={
        'name': 'Test Business',
        'owner': user,
        'is_active': True,
    }
)
if created:
    print(f"✅ Business creado: {business.name}")
else:
    print(f"✓ Business existe: {business.name}")

# 3. Crear Categoría
category, created = CatalogCategory.objects.get_or_create(
    business=business,
    name='Equipos Deportivos',
    defaults={
        'description': 'Categor\u00eda para equipos y ropa deportiva',
        'is_active': True,
        'sort_order': 0,
    }
)
if created:
    print(f"✅ Categor\u00eda creada: {category.name}")
else:
    print(f"✓ Categor\u00eda existe: {category.name}")

# 4. Crear Items (Producto)
item1, created = CatalogItem.objects.get_or_create(
    business=business,
    sku='CAMISETA-001',
    defaults={
        'name': 'Camiseta Deportiva',
        'category': category,
        'description': 'Camiseta de algod\u00f3n premium para deportes',
        'item_type': CatalogItem.ItemType.PRODUCT,
        'status': CatalogItem.Status.ACTIVE,
        'track_inventory': True,
        'stock_quantity': 50,
        'price': '29.99',
    }
)
if created:
    print(f"✅ Item creado: {item1.name} (SKU: {item1.sku})")
else:
    print(f"✓ Item existe: {item1.name}")

# 5. Crear Items (Producto 2)
item2, created = CatalogItem.objects.get_or_create(
    business=business,
    sku='ZAPATILLAS-001',
    defaults={
        'name': 'Zapatillas Running',
        'category': category,
        'description': 'Zapatillas para correr con excelente amortiguaci\u00f3n',
        'item_type': CatalogItem.ItemType.PRODUCT,
        'status': CatalogItem.Status.ACTIVE,
        'track_inventory': True,
        'stock_quantity': 30,
        'price': '79.99',
    }
)
if created:
    print(f"✅ Item creado: {item2.name} (SKU: {item2.sku})")
else:
    print(f"✓ Item existe: {item2.name}")

# 6. Crear Item (Servicio)
item3, created = CatalogItem.objects.get_or_create(
    business=business,
    sku='CONSULTORIA-001',
    defaults={
        'name': 'Consultor\u00eda de Fitness',
        'category': category,
        'description': 'Sesi\u00f3n de consultoria personalizada de fitness',
        'item_type': CatalogItem.ItemType.SERVICE,
        'status': CatalogItem.Status.ACTIVE,
        'track_inventory': False,  # Los servicios no tracking
        'price': '49.99',
    }
)
if created:
    print(f"✅ Item creado: {item3.name} (SKU: {item3.sku})")
else:
    print(f"✓ Item existe: {item3.name}")

print("\n" + "=" * 60)
print("DATOS DE PRUEBA LISTOS")
print("=" * 60)
print(f"\n📊 Resumen:")
print(f"  - Business: {business.name}")
print(f"  - Usuario: {user.username}")
print(f"  - Categoría: {category.name}")
print(f"  - Items creados:")
print(f"    1. {item1.name} (${item1.price}, stock={item1.stock_quantity})")
print(f"    2. {item2.name} (${item2.price}, stock={item2.stock_quantity})")
print(f"    3. {item3.name} (${item3.price}, sin tracking)")
print(f"\n🔐 Credenciales para login:")
print(f"  - Usuario: {user.username}")
print(f"  - Contraseña: testpass123")
print(f"  - URL: http://test.localhost:8000/app/catalog/orders/create/")
print("\n" + "=" * 60)
