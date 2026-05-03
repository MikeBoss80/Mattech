# 🚀 Quick Start: Using the Catalog System

## What You Can Do NOW

### 1. Create Products via Django Admin
```
http://localhost:8000/admin/catalog/catalogitem/
- Crear items (productos/servicios)
- Ver en tabla
- Editar/eliminar
```

### 2. Use REST API Directly

#### Create a Category
```bash
curl -X POST http://localhost:8000/api/v1/catalog/categories/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Camisetas deportivas",
    "description": "Ropa para deporte",
    "is_active": true,
    "sort_order": 1
  }'
```

#### Create a Product
```bash
curl -X POST http://localhost:8000/api/v1/catalog/items/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category": 1,
    "item_type": "product",
    "name": "Camiseta XL Azul",
    "sku": "CAMI-001",
    "price": "45000",
    "track_inventory": true,
    "stock_quantity": 100,
    "status": "active"
  }'
```

#### Create an Order
```bash
curl -X POST http://localhost:8000/api/v1/catalog/orders/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Juan Pérez",
    "customer_email": "juan@empresa.com",
    "customer_phone": "+57 300 000 0000",
    "tax_percentage": "19",
    "lines": [
      {
        "item": 1,
        "quantity": 5,
        "unit_price": "45000"
      }
    ]
  }'
```

#### Confirm an Order
```bash
curl -X POST http://localhost:8000/api/v1/catalog/orders/1/confirm/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## What You NEED to Do

### Phase 1: HTML Templates (Required for Web UI)

Create these 13 template files:

```bash
mkdir -p templates/catalog

# Dashboard
touch templates/catalog/dashboard.html

# Categories
touch templates/catalog/category_list.html
touch templates/catalog/category_form.html
touch templates/catalog/category_confirm_delete.html

# Items
touch templates/catalog/item_list.html
touch templates/catalog/item_form.html
touch templates/catalog/item_detail.html
touch templates/catalog/item_confirm_delete.html

# Inventory
touch templates/catalog/inventory_list.html
touch templates/catalog/inventory_movement_form.html

# Orders
touch templates/catalog/order_list.html
touch templates/catalog/order_form.html
touch templates/catalog/order_detail.html
touch templates/catalog/order_confirm_delete.html
```

Each template needs:
- Extend `workspace/base.html` for consistency
- Use Tailwind CSS classes (already installed)
- Include forms with Django form rendering
- Add action buttons for CRUD operations
- Display data in tables or cards

---

## Testing the System

### Test 1: Via Django Shell
```python
python manage.py shell

from apps.catalog.models import CatalogCategory, CatalogItem, SalesOrder
from apps.business.models import Business

# Get your business
business = Business.objects.first()

# Create category
cat = CatalogCategory.objects.create(
    business=business,
    name="Test Category"
)
print(f"Category created with slug: {cat.slug}")

# Create item
item = CatalogItem.objects.create(
    business=business,
    category=cat,
    item_type="product",
    name="Test Product",
    price=50000,
    track_inventory=True,
    stock_quantity=10
)
print(f"Item created: {item.name} (${item.price})")

# Create order
order = SalesOrder.objects.create(
    business=business,
    customer_name="Test Customer",
    customer_email="test@example.com",
    tax_percentage=19
)
print(f"Order created: {order.order_number}")
```

### Test 2: Via REST API (Postman or Insomnia)

1. **Authenticate:** Get token from `/api/token/` or use Django session
2. **Import collection:** Use endpoints from CATALOG_API_GUIDE.md
3. **Test CRUD:** Create, read, update, delete categories and items
4. **Test workflow:** Create order → confirm → pay → fulfill

### Test 3: Via Admin Interface
```
1. Login: http://localhost:8000/admin/
2. Go to: Catalog > Catalog Items
3. Create a test item
4. Verify auto-slug generation
5. Create inventory movements
```

---

## Common Issues & Solutions

### Issue: "No tienes permiso para acceder"
**Solution:** 
- Verify user is logged in
- Verify user has Owner/Admin/Editor role in business
- Check: User → Business Roles

### Issue: "Category must belong to a business"
**Solution:**
- Set `business` field in form or API
- All items must have `business_id` set

### Issue: "Services cannot track inventory"
**Solution:**
- If `item_type = 'service'`, set `track_inventory = False`
- Don't fill stock_quantity for services

### Issue: Order validation error "Stock insuficiente"
**Solution:**
- Check item stock_quantity
- Reduce order quantity below available stock

### Issue: 404 on `/app/catalog/`
**Solution:**
- Verify URLs are included: check `apps/workspace/urls.py`
- Check templates exist in `templates/catalog/`
- Verify user is logged in

---

## Architecture Overview

```
┌─────────────────────────────────────┐
│   REST API Clients                  │
│   (Mobile, External, JavaScript)    │
└────────────────┬────────────────────┘
                 │
        /api/v1/catalog/
                 │
┌────────────────┴────────────────────┐
│   DRF ViewSets (API Views)          │
│   - CatalogCategoryViewSet          │
│   - CatalogItemViewSet              │
│   - InventoryMovementViewSet        │
│   - SalesOrderViewSet               │
└────────────────┬────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
   ┌────▼─────┐    ┌─────▼────┐
   │ Forms    │    │Serializers│
   │ (Django) │    │ (DRF)     │
   └────┬─────┘    └─────┬────┘
        │                │
   ┌────▼────────────────▼────┐
   │  Models                  │
   │  (ORM/Database/PostgreSQL)
   └──────────────────────────┘
                 │
┌────────────────┴────────────────────┐
│   Web UI (Templates)                │
│   /app/catalog/                     │
│   (HTML + Tailwind CSS + JavaScript)│
│   TÚ IMPLEMENTAS ←───────────────── │
└─────────────────────────────────────┘
```

---

## Checklist: Ready for Production?

- [x] Models created and validated
- [x] Migrations applied
- [x] Forms working
- [x] Serializers ready
- [x] ViewSets registered
- [x] Permissions configured
- [x] Admin interface working
- [x] API endpoints ready
- [x] Multi-tenancy working
- [ ] HTML templates created
- [ ] CSS styling complete
- [ ] JavaScript interactions added
- [ ] Image upload working
- [ ] Unit tests written
- [ ] Load tests passed
- [ ] Documentation complete

---

## Recommended Implementation Order

### Week 1: Foundation
1. Create base template (extends workspace/base.html)
2. Create dashboard template
3. Create category list/form templates
4. Test admin UI

### Week 2: Items & Inventory
5. Create item list/form templates
6. Create item detail template
7. Create inventory templates
8. Test CRUD operations

### Week 3: Orders & Polish
9. Create order templates
10. Add JavaScript for interactions
11. Add image upload integration
12. Polish UI/UX

### Week 4: Testing & Deployment
13. Write unit tests
14. Test all workflows
15. Document for users
16. Deploy to production

---

## File References

- **Models:** [apps/catalog/models.py](apps/catalog/models.py)
- **Forms:** [apps/catalog/forms.py](apps/catalog/forms.py)
- **Serializers:** [apps/catalog/serializers.py](apps/catalog/serializers.py)
- **API Views:** [apps/catalog/views.py](apps/catalog/views.py)
- **Template Views:** [apps/catalog/workspace_views.py](apps/catalog/workspace_views.py)
- **URLs:** [apps/catalog/urls.py](apps/catalog/urls.py)
- **API Docs:** [CATALOG_API_GUIDE.md](CATALOG_API_GUIDE.md)
- **Template Guide:** [TEMPLATES_IMPLEMENTATION_GUIDE.md](TEMPLATES_IMPLEMENTATION_GUIDE.md)

---

## Commands to Run Now

```bash
# Validate setup
python manage.py check

# Access admin
python manage.py runserver
# then visit http://localhost:8000/admin/

# Test API
curl http://localhost:8000/api/v1/catalog/categories/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Django shell for testing
python manage.py shell
```

---

## FAQ

**Q: Can I use the API without creating templates?**
A: Yes. The API is fully functional. Templates are only needed for web UI.

**Q: What's the difference between `views.py` and `workspace_views.py`?**
A: `views.py` = REST API (JSON). `workspace_views.py` = Web UI (HTML).

**Q: Do I need to migrate anything?**
A: No. Migrations are already applied.

**Q: How do I test the API?**
A: Use curl, Postman, Insomnia, or directly in JavaScript. See CATALOG_API_GUIDE.md.

**Q: Can I customize the order workflow?**
A: Yes. Modify `SalesOrder.Status` choices and update validators.

**Q: How do I backup inventory?**
A: InventoryMovement table contains full audit trail. Export to CSV.

---

## Support

1. Check CATALOG_API_GUIDE.md for endpoint details
2. Check TEMPLATES_IMPLEMENTATION_GUIDE.md for HTML examples
3. Run `python manage.py check` to validate
4. Check Django admin to verify data
5. Review model clean() methods for validation logic

---

**Ready to implement templates?** Start with TEMPLATES_IMPLEMENTATION_GUIDE.md! 🎉
