"""
Management command to create test data for order formset testing.
Usage: python manage.py create_test_data
"""

from django.core.management.base import BaseCommand
from apps.users.models import User
from apps.business.models import Business
from apps.catalog.models import CatalogCategory, CatalogItem
from apps.themes.models import Theme


class Command(BaseCommand):
    help = 'Crear datos de prueba para el flujo de órdenes con formsets'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('CREANDO DATOS DE PRUEBA'))
        self.stdout.write(self.style.SUCCESS('=' * 60))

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
            self.stdout.write(self.style.SUCCESS(f'✅ Usuario creado: {user.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Usuario existe: {user.username}'))

        # 2. Crear Business (tenant)
        # Primero obtener un theme activo
        theme = Theme.objects.filter(is_active=True).first()
        if not theme:
            self.stdout.write(self.style.ERROR('❌ No hay temas activos. Crea uno primero.'))
            return
        
        business, created = Business.objects.get_or_create(
            slug='test',
            defaults={
                'name': 'Test Business',
                'owner': user,
                'primary_domain': 'test.mattech.local',
                'theme': theme,
                'is_active': True,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Business creado: {business.name}'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Business existe: {business.name}'))

        # 3. Crear Categoría
        category, created = CatalogCategory.objects.get_or_create(
            business=business,
            name='Equipos Deportivos',
            defaults={
                'description': 'Categoría para equipos y ropa deportiva',
                'is_active': True,
                'sort_order': 0,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Categoría creada: {category.name}'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Categoría existe: {category.name}'))

        # 4. Crear Items (Producto 1)
        item1, created = CatalogItem.objects.get_or_create(
            business=business,
            sku='CAMISETA-001',
            defaults={
                'name': 'Camiseta Deportiva',
                'category': category,
                'description': 'Camiseta de algodón premium para deportes',
                'item_type': CatalogItem.ItemType.PRODUCT,
                'status': CatalogItem.Status.ACTIVE,
                'track_inventory': True,
                'stock_quantity': 50,
                'price': '29.99',
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Item creado: {item1.name} (SKU: {item1.sku})'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Item existe: {item1.name}'))

        # 5. Crear Items (Producto 2)
        item2, created = CatalogItem.objects.get_or_create(
            business=business,
            sku='ZAPATILLAS-001',
            defaults={
                'name': 'Zapatillas Running',
                'category': category,
                'description': 'Zapatillas para correr con excelente amortiguación',
                'item_type': CatalogItem.ItemType.PRODUCT,
                'status': CatalogItem.Status.ACTIVE,
                'track_inventory': True,
                'stock_quantity': 30,
                'price': '79.99',
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Item creado: {item2.name} (SKU: {item2.sku})'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Item existe: {item2.name}'))

        # 6. Crear Item (Servicio)
        item3, created = CatalogItem.objects.get_or_create(
            business=business,
            sku='CONSULTORIA-001',
            defaults={
                'name': 'Consultoría de Fitness',
                'category': category,
                'description': 'Sesión de consultoria personalizada de fitness',
                'item_type': CatalogItem.ItemType.SERVICE,
                'status': CatalogItem.Status.ACTIVE,
                'track_inventory': False,
                'price': '49.99',
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Item creado: {item3.name} (SKU: {item3.sku})'))
        else:
            self.stdout.write(self.style.WARNING(f'✓ Item existe: {item3.name}'))

        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60))
        self.stdout.write(self.style.SUCCESS('DATOS DE PRUEBA LISTOS'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        
        self.stdout.write(f'\n📊 Resumen:')
        self.stdout.write(f'  - Business: {business.name}')
        self.stdout.write(f'  - Usuario: {user.username}')
        self.stdout.write(f'  - Categoría: {category.name}')
        self.stdout.write(f'  - Items creados:')
        self.stdout.write(f'    1. {item1.name} (${item1.price}, stock={item1.stock_quantity})')
        self.stdout.write(f'    2. {item2.name} (${item2.price}, stock={item2.stock_quantity})')
        self.stdout.write(f'    3. {item3.name} (${item3.price}, sin tracking)')
        
        self.stdout.write(f'\n🔐 Credenciales para login:')
        self.stdout.write(f'  - Usuario: {user.username}')
        self.stdout.write(f'  - Contraseña: testpass123')
        self.stdout.write(f'  - URL: http://test.localhost:8000/app/catalog/orders/create/')
        
        self.stdout.write(self.style.SUCCESS('\n' + '=' * 60))
