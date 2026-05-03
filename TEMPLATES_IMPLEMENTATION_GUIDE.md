# 📱 Next: HTML Templates with Tailwind

## Overview
El backend está listo. Ahora necesitamos crear los templates HTML para renderizar las vistas en el workspace.

## Pasos a Implementar

### 1. Crear estructura de directorios
```bash
mkdir -p templates/catalog
```

### 2. Templates a Crear

#### Base Template (Extiende workspace/base.html)
Archivo: `templates/catalog/base.html`
- Navbar con opciones para: Dashboard, Items, Categorías, Inventario, Órdenes
- Sidebar con enlace a "Catálogo"
- Bloque de contenido principal

#### Dashboard
Archivo: `templates/catalog/dashboard.html`
- Cards con stats (total items, categorías, órdenes pendientes)
- Widget de "Stock bajo" (Red alert para items con stock < threshold)
- Órdenes recientes
- Quick action buttons (+ Crear producto, + Crear orden, etc)

#### Categorías

**Templates/catalog/category_list.html**
- Tabla con: Nombre, Items, Active, Acciones (Edit/Delete)
- Botón: + Crear Categoría
- Búsqueda rápida

**templates/catalog/category_form.html**
- Form (nombre, descripción, is_active, sort_order)
- Validación en vivo
- Guardar / Cancelar

**templates/catalog/category_confirm_delete.html**
- Confirmación con contexto ("Tienes X items en esta categoría")

#### Items

**templates/catalog/item_list.html**
- Grid o tabla: Imagen (thumbnail), Nombre, Tipo, Precio, Stock, Status, Acciones
- Filtros: Tipo (product/service), Status (draft/active/archived), Categoría, Búsqueda
- Botón: + Crear Item
- Badges para: "Featured", "Bajo stock"

**templates/catalog/item_form.html**
- Tabs o Sections:
  1. **Información:** name, category, item_type (radio), status
  2. **Descripción:** short_description, description (rico editor opcional)
  3. **Precios:** price, compare_at_price, currency
  4. **Inventario:** toggle track_inventory → mostrar/ocultar campos stock
  5. **Imagen:** input file con preview
- Validaciones reales-time (JS)
- Guardar / Cancelar

**templates/catalog/item_detail.html**
- Card principal con: nombre, tipo, precio, descripción
- Si es PRODUCT con track_inventory: mostrar stock actual + widget de movimientos recientes
- Botones: Editar, Duplicar, Eliminar
- Si hay movimientos: tabla con historial (tipo, qty, fecha)

**templates/catalog/item_confirm_delete.html**
- Confirmación: mostrar item, advertencia si hay órdenes con este item

#### Inventario

**templates/catalog/inventory_list.html**
- Tabla: Producto, Stock actual, Threshold, % usado, Acciones
- Resaltar en rojo si stock ≤ threshold
- Botón por fila: "Registrar movimiento"
- Botón global: + Movimiento manual

**templates/catalog/inventory_movement_form.html**
- Selector de producto (pre-filtered a solo PRODUCTS con track_inventory)
- Radio/select: Tipo movimiento (inbound, outbound, adjustment, return)
- Input: Cantidad
- Input: Notas (opcional)
- Mostrar: Stock actual del producto
- Botón: Registrar movimiento → Vuelve a lista

#### Órdenes

**templates/catalog/order_list.html**
- Tabla: Order#, Cliente, Estado (badge con color), Total, Creada, Acciones
- Filtro por estado (Draft, Confirmed, Paid, Fulfilled, Cancelled)
- Búsqueda por order_number o cliente
- Botón: + Crear orden

Estados con colores:
```
draft       → gris
confirmed   → azul
paid        → verde
fulfilled   → verde oscuro
cancelled   → rojo
```

**templates/catalog/order_form.html** (crear nueva)
- Campos: nombre, email, teléfono, notas
- Submitea y redirige a detail (en draft)

**templates/catalog/order_detail.html**
- Header: Order#, estado (badge), botones de acción
- Section 1: Datos del cliente (nombre, email, teléfono, notas)
- Section 2: Líneas de la orden
  - Tabla: Producto, SKU, Cant, Precio unitario, Subtotal
  - Botón + Agregar línea (si draft)
  - Botón X Eliminar línea (si draft)
- Section 3: Totales
  - Subtotal: SUM(line_total)
  - Impuesto: subtotal × tax_percentage%
  - Total: subtotal + impuesto
- Section 4: Acciones (si draft)
  - Botón: Confirmar → POST confirm/
  - Botón: Cancelar → POST cancel/
  - Botón: Eliminar → POST delete/
- Section 5: Acciones (si confirmed)
  - Botón: Marcar pagada → POST pay/
  - Botón: Cancelar → POST cancel/
- Section 6: Acciones (si paid)
  - Botón: Marcar cumplida → POST fulfill/
  - Botón: Cancelar → POST cancel/

**templates/catalog/order_confirm_delete.html**
- Confirmación solo si draft

---

## Estructura de Formularios (Tailwind Classes)

### Formulario Estándar
```html
<form method="post" class="space-y-6">
  {% csrf_token %}
  
  <!-- Campo de texto -->
  <div class="space-y-2">
    <label for="{{ field.id_for_label }}" class="block text-sm font-medium text-gray-700">
      {{ field.label }}
    </label>
    {{ field }}
    {% if field.errors %}
      <p class="text-red-500 text-sm">{{ field.errors.0 }}</p>
    {% endif %}
  </div>
  
  <!-- Botones -->
  <div class="flex gap-3">
    <button type="submit" class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
      Guardar
    </button>
    <a href="{% url 'app:list' %}" class="px-4 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300">
      Cancelar
    </a>
  </div>
</form>
```

### Tabla Estándar
```html
<table class="w-full border-collapse">
  <thead class="bg-gray-100 border-b-2 border-gray-300">
    <tr>
      <th class="text-left px-4 py-2 font-semibold text-gray-700">Columna</th>
      <th class="text-right px-4 py-2 font-semibold text-gray-700">Acciones</th>
    </tr>
  </thead>
  <tbody>
    {% for item in items %}
      <tr class="border-b border-gray-200 hover:bg-gray-50">
        <td class="px-4 py-3">{{ item.name }}</td>
        <td class="text-right px-4 py-3 space-x-2">
          <a href="{% url 'app:edit' item.id %}" class="text-blue-600 hover:underline">Editar</a>
          <a href="{% url 'app:delete' item.id %}" class="text-red-600 hover:underline">Eliminar</a>
        </td>
      </tr>
    {% empty %}
      <tr><td colspan="2" class="text-center py-4 text-gray-500">Sin resultados</td></tr>
    {% endtable %}
  </tbody>
</table>
```

---

## Mensajes de Éxito/Error

Django messages ya están integrados. En template:
```html
{% if messages %}
  {% for message in messages %}
    <div class="alert {% if message.tags %}alert-{{ message.tags }}{% endif %}">
      {{ message }}
    </div>
  {% endfor %}
{% endif %}
```

---

## File Input para Imágenes

```html
<div class="space-y-2">
  <label class="block text-sm font-medium text-gray-700">Imagen</label>
  <input 
    type="file" 
    name="image" 
    accept="image/*" 
    class="form-input"
    onchange="previewImage(event)"
  >
  <img id="preview" class="w-32 h-32 object-cover rounded" style="display:none;">
</div>

<script>
function previewImage(event) {
  const reader = new FileReader();
  reader.onload = function() {
    const preview = document.getElementById('preview');
    preview.src = reader.result;
    preview.style.display = 'block';
  };
  reader.readAsDataURL(event.target.files[0]);
}
</script>
```

---

## JavaScript para Interfaz Interactiva

### Ocultar campos por tipo de item
```javascript
function handleItemTypeChange() {
  const itemType = document.querySelector('[name="item_type"]').value;
  const inventorySection = document.getElementById('inventory-section');
  
  if (itemType === 'service') {
    inventorySection.style.display = 'none';
    document.querySelector('[name="track_inventory"]').checked = false;
  } else {
    inventorySection.style.display = 'block';
  }
}

document.addEventListener('DOMContentLoaded', handleItemTypeChange);
document.querySelector('[name="item_type"]').addEventListener('change', handleItemTypeChange);
```

### Calcular totales de orden en vivo
```javascript
function updateLineTotal() {
  const quantities = document.querySelectorAll('[name="quantity"]');
  const unitPrices = document.querySelectorAll('[name="unit_price"]');
  
  let subtotal = 0;
  quantities.forEach((qty, i) => {
    const price = parseFloat(unitPrices[i].value) || 0;
    subtotal += parseInt(qty.value || 0) * price;
  });
  
  const taxRate = 0.19; // IVA
  const tax = subtotal * taxRate;
  const total = subtotal + tax;
  
  document.getElementById('subtotal').textContent = subtotal.toLocaleString('es-CO', { style: 'currency', currency: 'COP' });
  document.getElementById('tax').textContent = tax.toLocaleString('es-CO', { style: 'currency', currency: 'COP' });
  document.getElementById('total').textContent = total.toLocaleString('es-CO', { style: 'currency', currency: 'COP' });
}

document.addEventListener('change', updateLineTotal);
document.addEventListener('input', updateLineTotal);
```

---

## Recomendaciones

1. **Extender workspace/base.html** para mantener consistencia con el resto del panel
2. **Usar Tailwind CSS** para speedup (ya está instalado)
3. **Validación del lado del cliente** con JS (mejor UX)
4. **Confirmar acciones destructivas** (DELETE)
5. **Indicadores visuales** de carga (spinner en botones)
6. **Responsive design** (mobile-friendly)
7. **Paginación** en listas con más de 20 items

---

## Files to Create

```
templates/catalog/
├── base.html                          # Extender workspace/base.html
├── dashboard.html
├── category_list.html
├── category_form.html
├── category_confirm_delete.html
├── item_list.html
├── item_form.html
├── item_detail.html
├── item_confirm_delete.html
├── inventory_list.html
├── inventory_movement_form.html
├── order_list.html
├── order_form.html
├── order_detail.html
└── order_confirm_delete.html
```

## Summary

Ahora tienes:
- ✅ Modelos (BD)
- ✅ Migraciones (aplicadas)
- ✅ Forms (validación)
- ✅ Serializers (JSON)
- ✅ ViewSets (API REST)
- ✅ Workspace Views (templates)
- ✅ URLs (routing)
- ✅ Permisos (auth)
- **⏳ Templates (pendiente → TÚ implementas)**

El backend ya está completamente listoño para recibir requests. Solo falta la interfaz visual (HTML).

