# 📦 Catalog CRUD API & Workspace Views

## Overview

Se han creado los siguientes componentes para gestionar el catálogo de productos/servicios, inventario y órdenes de venta:

### 1. **API REST Endpoints** (DRF ViewSets)
Ubicación: `apps/api/urls.py` (rutas registradas)  
Prefix: `/api/v1/catalog/`

### 2. **Forms Django** (Validación y rendering HTML)
Ubicación: `apps/catalog/forms.py`  
Usado en: Vistas basadas en templates

### 3. **Serializers DRF** (Serialización JSON)
Ubicación: `apps/catalog/serializers.py`  
Usado en: ViewSets API REST

### 4. **Workspace Views** (Template-based CRUD)
Ubicación: `apps/catalog/workspace_views.py` → Rutas en `apps/catalog/urls.py`  
Integradas en: `/app/catalog/`

---

## 🔌 API REST Endpoints

### Authentication
- Todos los endpoints requieren usuario autenticado (`IsAuthenticated`)
- El usuario debe ser **Owner/Admin/Editor** del business actual (`IsBusinessOwnerOrManager`)

### Categories

```bash
# Listar categorías del negocio
GET /api/v1/catalog/categories/
Query params: ?search=nombre&ordering=-sort_order

# Crear categoría
POST /api/v1/catalog/categories/
{
  "name": "Camisetas",
  "description": "Categoría de camisetas",
  "is_active": true,
  "sort_order": 1
}

# Detalle
GET /api/v1/catalog/categories/{id}/

# Editar
PUT /api/v1/catalog/categories/{id}/
PATCH /api/v1/catalog/categories/{id}/

# Eliminar
DELETE /api/v1/catalog/categories/{id}/
```

### Items (Productos / Servicios)

```bash
# Listar con filtros
GET /api/v1/catalog/items/
Query params:
  ?type=product        # product | service
  ?status=active       # draft | active | archived
  ?featured=true
  ?category=<id>
  ?search=nombre

# Crear
POST /api/v1/catalog/items/
{
  "category": <category_id>,
  "item_type": "product",  # o "service"
  "name": "Camiseta XL Azul",
  "sku": "CAMI-XL-AZUL",
  "short_description": "Camiseta deportiva talla XL",
  "description": "Descripción larga...",
  "price": "45000",        # En COP (o moneda del business)
  "compare_at_price": "55000",  # Precio original (opcional)
  "currency": "COP",
  "track_inventory": true,  # Usar solo para products
  "stock_quantity": 50,
  "low_stock_threshold": 10,
  "is_featured": false,
  "status": "active"
}

# Detalle
GET /api/v1/catalog/items/{id}/

# Editar
PUT /api/v1/catalog/items/{id}/

# Eliminar
DELETE /api/v1/catalog/items/{id}/

# Duplicar item (crea copia en estado draft)
POST /api/v1/catalog/items/{id}/duplicate/

# Historial de inventario
GET /api/v1/catalog/items/{id}/stock-history/
```

### Inventory Movements

```bash
# Listar movimientos (auditoría)
GET /api/v1/catalog/inventory-movements/

# Registrar movimiento (entrada/salida/ajuste)
POST /api/v1/catalog/inventory-movements/
{
  "item": <item_id>,
  "movement_type": "inbound",  # inbound, outbound, adjustment, sale, return, reserved, released
  "quantity": 10,
  "notes": "Recepción de proveedor"
}

# Detalle
GET /api/v1/catalog/inventory-movements/{id}/

# No se puede editar ni eliminar (auditoría inmutable)
```

### Sales Orders

```bash
# Listar órdenes
GET /api/v1/catalog/orders/
Query params:
  ?status=draft        # draft, confirmed, paid, fulfilled, cancelled
  ?search=order_number

# Crear orden
POST /api/v1/catalog/orders/
{
  "customer_name": "Juan Pérez",
  "customer_email": "juan@empresa.com",
  "customer_phone": "+57 300 000 0000",
  "tax_percentage": "19",  # IVA u otro impuesto
  "notes": "Notas internas",
  "lines": [
    {
      "item": <item_id>,
      "quantity": 5,
      "unit_price": "45000"
    },
    ...
  ]
}

# Detalle con líneas desglosadas
GET /api/v1/catalog/orders/{id}/

# Editar datos del cliente (solo si draft)
PUT /api/v1/catalog/orders/{id}/
PATCH /api/v1/catalog/orders/{id}/

# Transiciones de estado

# Confirmar (draft → confirmed)
POST /api/v1/catalog/orders/{id}/confirm/

# Marcar pagada (confirmed → paid)
POST /api/v1/catalog/orders/{id}/pay/

# Marcar cumplida (paid → fulfilled)
POST /api/v1/catalog/orders/{id}/fulfill/

# Cancelar (cualquier estado → cancelled)
POST /api/v1/catalog/orders/{id}/cancel/

# Agregar línea a orden (solo si draft)
POST /api/v1/catalog/orders/{id}/add-line/
{
  "item": <item_id>,
  "quantity": 2,
  "unit_price": "45000"
}

# Eliminar línea (solo si draft)
DELETE /api/v1/catalog/orders/{id}/remove-line/?line_id=<line_id>

# Eliminar orden (solo si draft)
DELETE /api/v1/catalog/orders/{id}/
```

---

## 🖥️ Workspace Views (Templates)

Accesibles en: **`/app/catalog/`** (requieren login + permisos en business)

### Dashboard
- `GET /app/catalog/`
- Stats: Total categorías, items, órdenes, stock bajo, órdenes pendientes

### Categories
- `GET /app/catalog/categories/` — Lista
- `GET /app/catalog/categories/create/` — Formulario crear
- `GET /app/catalog/categories/<id>/edit/` — Formulario editar
- `POST /app/catalog/categories/<id>/delete/` — Eliminar

### Items
- `GET /app/catalog/items/` — Lista con filtros (type, status, search)
- `GET /app/catalog/items/create/` — Formulario crear
- `GET /app/catalog/items/<id>/` — Detalle
- `GET /app/catalog/items/<id>/edit/` — Formulario editar
- `POST /app/catalog/items/<id>/delete/` — Eliminar
- `POST /app/catalog/items/<id>/duplicate/` — Duplicar

### Inventory
- `GET /app/catalog/inventory/` — Lista de productos con stock
- `GET /app/catalog/inventory/<item_id>/add-movement/` — Formulario movimiento

### Orders
- `GET /app/catalog/orders/` — Lista con filtro por estado
- `GET /app/catalog/orders/create/` — Crear orden (draft)
- `GET /app/catalog/orders/<id>/` — Detalle + transiciones
- `GET /app/catalog/orders/<id>/edit/` — Editar datos cliente
- `POST /app/catalog/orders/<id>/confirm/` — Confirmar
- `POST /app/catalog/orders/<id>/cancel/` — Cancelar
- `POST /app/catalog/orders/<id>/delete/` — Eliminar (solo draft)

---

## 📋 Forms Disponibles

Ubicación: `apps/catalog/forms.py`

### CatalogCategoryForm
```python
from apps.catalog.forms import CatalogCategoryForm

form = CatalogCategoryForm(data=request.POST)
# Fields: name, description, is_active, sort_order
```

### CatalogItemForm
```python
from apps.catalog.forms import CatalogItemForm

form = CatalogItemForm(
    data=request.POST,
    files=request.FILES,
    business=business  # Filtra categorías by business
)
# Fields: category, item_type, name, sku, descriptions, prices, inventory, status
# Validaciones:
#   - Servicios no pueden rastrear inventario
#   - Precios ≥ 0
```

### InventoryMovementForm
```python
from apps.catalog.forms import InventoryMovementForm

form = InventoryMovementForm(
    data=request.POST,
    business=business
)
# Fields: item (solo productos del business), movement_type, quantity
```

### SalesOrderForm
```python
from apps.catalog.forms import SalesOrderForm

form = SalesOrderForm(data=request.POST)
# Fields: customer_name, customer_email, customer_phone, notes
```

### SalesOrderLineForm
```python
from apps.catalog.forms import SalesOrderLineForm

form = SalesOrderLineForm(
    data=request.POST,
    business=business,
    order=order_instance
)
# Fields: item, quantity, unit_price
# Validaciones:
#   - Stock disponible si es producto con tracking
```

---

## 🔐 Permisos

### REST API
```python
permission_classes = [IsAuthenticated, IsBusinessOwnerOrManager]
```

Requiere:
- Usuario autenticado
- Usuario con rol **Owner/Admin/Editor** en `current_business`
- GET/POST/PUT/DELETE según capacidades

### Workspace Views
```python
class MyView(BusinessPermissionMixin, ListView):
    # Hereda LoginRequiredMixin
    # Valida que request.business exista y usuario tenga rol
```

Requiere:
- Usuario autenticado
- `request.business` establecido por middleware
- Role en el business

---

## 🚀 Ejemplos de Uso

### Python (requests)
```python
import requests

BASE_URL = "http://localhost:8000/api/v1/catalog"
HEADERS = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

# Crear categoría
response = requests.post(
    f"{BASE_URL}/categories/",
    json={
        "name": "Camisetas",
        "description": "Camisetas deportivas",
        "is_active": True,
        "sort_order": 1
    },
    headers=HEADERS
)
print(response.json())

# Crear producto
response = requests.post(
    f"{BASE_URL}/items/",
    json={
        "category": category_id,
        "item_type": "product",
        "name": "Camiseta XL",
        "sku": "CAMI-001",
        "price": "45000",
        "track_inventory": True,
        "stock_quantity": 100,
        "status": "active"
    },
    headers=HEADERS
)
print(response.json())

# Crear orden
order_data = {
    "customer_name": "Juan Pérez",
    "customer_email": "juan@company.com",
    "tax_percentage": "19",
    "lines": [
        {
            "item": item_id,
            "quantity": 5,
            "unit_price": "45000"
        }
    ]
}
response = requests.post(
    f"{BASE_URL}/orders/",
    json=order_data,
    headers=HEADERS
)
order = response.json()
print(f"Orden creada: {order['order_number']}")

# Confirmar orden
response = requests.post(
    f"{BASE_URL}/orders/{order['id']}/confirm/",
    headers=HEADERS
)
print(response.json())
```

### JavaScript / Fetch
```javascript
const API_URL = "http://localhost:8000/api/v1/catalog";
const token = localStorage.getItem("access_token");

async function createCategory(name) {
  const response = await fetch(`${API_URL}/categories/`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${token}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      name: name,
      description: "Auto-created",
      is_active: true,
      sort_order: 0
    })
  });
  return response.json();
}

async function createOrder(customerName, lines) {
  const response = await fetch(`${API_URL}/orders/`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${token}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      customer_name: customerName,
      customer_email: "customer@example.com",
      tax_percentage: "19",
      lines: lines
    })
  });
  return response.json();
}

// Uso
const order = await createOrder("Client Name", [
  { item: 123, quantity: 5, unit_price: "45000" }
]);
console.log(`Orden creada: ${order.order_number}`);
```

---

## ✅ Checklist de Implementación

- [x] Models (CatalogCategory, CatalogItem, InventoryMovement, SalesOrder, SalesOrderLine)
- [x] Migrations (aplicadas y verificadas)
- [x] Forms (validación y rendering HTML Django)
- [x] Serializers (JSON para API REST)
- [x] ViewSets DRF (endpoints REST completos)
- [x] Workspace views (vistas basadas en templates, CRUD)
- [x] URLs (rutas agregadas a workspace)
- [x] Permissions (IsBusinessOwnerOrManager)
- [x] Admin interface (registrado)
- [ ] Templates (próximo: crear HTML con Tailwind)
- [ ] Tests unitarios
- [ ] Integración con MediaLibrary (imágenes de items)

---

## 📝 Notas Importantes

1. **Multi-tenancy:** Todos los modelos filtra automáticamente por `business`
2. **Permisos:** No se puede ver/editar data de otro business
3. **Inventario:** InventoryMovement es inmutable (auditoría)
4. **Órdenes:** Solo draft se puede editar; confirmada es inmutable
5. **Line snapshots:** Guarda nombre/SKU del item al momento de crear la línea (previene inconsistencias)
6. **Auto-totals:** SalesOrder calcula `subtotal + impuesto = total` automáticamente
7. **Order numbers:** Auto-generados con prefijo: `PREFIX-NNNNNN` (ej: "TIENDA-000001")

---

## 🔗 Links Útiles

- API Root: `/api/v1/`
- Browsable API: `/api/v1/catalog/items/` (en desarrollo)
- Admin: `/admin/catalog/`
- Workspace: `/app/catalog/`

---

## 📞 Support

Si hay errores de permiso o validación:
1. Verificar que `request.user.current_business` esté establecido
2. Verificar que usuario tenga rol en el business
3. Revisar logs: `apps.catalog` logger
4. Executar `python manage.py check` para validar

