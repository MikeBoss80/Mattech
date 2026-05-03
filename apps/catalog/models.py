from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils.text import slugify

from apps.core.models import BaseModel


class CatalogCategory(BaseModel):
    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='catalog_categories',
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'catalog_categories'
        ordering = ['sort_order', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['business', 'slug'],
                name='catalog_category_unique_slug_per_business',
            ),
        ]
        indexes = [
            models.Index(fields=['business', 'is_active']),
        ]

    def _generate_unique_slug(self):
        base_slug = slugify(self.name) or 'category'
        slug = base_slug
        counter = 2
        while CatalogCategory.objects.filter(business=self.business, slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def save(self, *args, **kwargs):
        if not self.business_id:
            raise ValidationError('Category must belong to a business.')
        if not self.slug:
            self.slug = self._generate_unique_slug()
        else:
            self.slug = slugify(self.slug)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.business.name} - {self.name}"


class CatalogItem(BaseModel):
    class ItemType(models.TextChoices):
        PRODUCT = 'product', 'Product'
        SERVICE = 'service', 'Service'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ACTIVE = 'active', 'Active'
        ARCHIVED = 'archived', 'Archived'

    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='catalog_items',
    )
    category = models.ForeignKey(
        CatalogCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='items',
    )

    item_type = models.CharField(max_length=20, choices=ItemType.choices, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)

    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200)
    sku = models.CharField(max_length=80, blank=True)

    short_description = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='COP')

    track_inventory = models.BooleanField(default=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=0)

    is_featured = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'catalog_items'
        ordering = ['-is_featured', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['business', 'slug'],
                name='catalog_item_unique_slug_per_business',
            ),
            models.UniqueConstraint(
                fields=['business', 'sku'],
                condition=~Q(sku=''),
                name='catalog_item_unique_sku_per_business',
            ),
            models.CheckConstraint(
                check=Q(price__gte=0),
                name='catalog_item_price_non_negative',
            ),
            models.CheckConstraint(
                check=Q(compare_at_price__isnull=True) | Q(compare_at_price__gte=0),
                name='catalog_item_compare_price_non_negative',
            ),
            models.CheckConstraint(
                check=Q(item_type='product') | (Q(track_inventory=False) & Q(stock_quantity=0)),
                name='catalog_item_service_inventory_consistency',
            ),
        ]
        indexes = [
            models.Index(fields=['business', 'status']),
            models.Index(fields=['business', 'item_type']),
            models.Index(fields=['business', 'is_featured']),
            models.Index(fields=['business', 'category']),
        ]

    def _generate_unique_slug(self):
        base_slug = slugify(self.name) or 'item'
        slug = base_slug
        counter = 2
        while CatalogItem.objects.filter(business=self.business, slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def clean(self):
        if not self.business_id:
            raise ValidationError('Item must belong to a business.')

        if self.category and self.category.business_id != self.business_id:
            raise ValidationError('Category must belong to the same business as the item.')

        if self.compare_at_price is not None and self.compare_at_price < self.price:
            raise ValidationError('Compare-at price cannot be lower than price.')

        if self.item_type == self.ItemType.SERVICE:
            if self.track_inventory:
                raise ValidationError('Services cannot track inventory.')
            if self.stock_quantity != 0:
                raise ValidationError('Services must have stock quantity 0.')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        else:
            self.slug = slugify(self.slug)
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.business.name} - {self.name}"


class InventoryMovement(BaseModel):
    class MovementType(models.TextChoices):
        INBOUND = 'inbound', 'Inbound'
        OUTBOUND = 'outbound', 'Outbound'
        ADJUSTMENT = 'adjustment', 'Adjustment'
        SALE = 'sale', 'Sale'
        RETURN = 'return', 'Return'
        RESERVED = 'reserved', 'Reserved'
        RELEASED = 'released', 'Released'

    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='inventory_movements',
    )
    item = models.ForeignKey(
        CatalogItem,
        on_delete=models.PROTECT,
        related_name='inventory_movements',
    )
    movement_type = models.CharField(max_length=20, choices=MovementType.choices, db_index=True)
    quantity = models.PositiveIntegerField()
    previous_stock = models.PositiveIntegerField()
    new_stock = models.PositiveIntegerField()

    reference_type = models.CharField(max_length=60, blank=True)
    reference_id = models.CharField(max_length=80, blank=True)
    notes = models.CharField(max_length=255, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_movements_created',
    )

    class Meta:
        db_table = 'inventory_movements'
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                check=Q(quantity__gt=0),
                name='inventory_movement_quantity_positive',
            ),
        ]
        indexes = [
            models.Index(fields=['business', 'item', '-created_at']),
            models.Index(fields=['business', 'movement_type', '-created_at']),
        ]

    def clean(self):
        if self.item.business_id != self.business_id:
            raise ValidationError('Inventory movement item must belong to the same business.')
        if self.item.item_type != CatalogItem.ItemType.PRODUCT:
            raise ValidationError('Inventory movements are allowed only for products.')

        if self.new_stock < 0:
            raise ValidationError('New stock cannot be negative.')

        if self.movement_type in [self.MovementType.INBOUND, self.MovementType.RETURN, self.MovementType.RELEASED]:
            expected_new = self.previous_stock + self.quantity
            if self.new_stock != expected_new:
                raise ValidationError('Inbound/return/released movement must increase stock by quantity.')

        elif self.movement_type in [self.MovementType.OUTBOUND, self.MovementType.SALE, self.MovementType.RESERVED]:
            if self.previous_stock < self.quantity:
                raise ValidationError('Insufficient stock for outbound/sale/reserved movement.')
            expected_new = self.previous_stock - self.quantity
            if self.new_stock != expected_new:
                raise ValidationError('Outbound/sale/reserved movement must decrease stock by quantity.')

        # ADJUSTMENT is intentionally flexible for manual reconciliation.

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class SalesOrder(BaseModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        CONFIRMED = 'confirmed', 'Confirmed'
        PAID = 'paid', 'Paid'
        FULFILLED = 'fulfilled', 'Fulfilled'
        CANCELLED = 'cancelled', 'Cancelled'

    business = models.ForeignKey(
        'business.Business',
        on_delete=models.CASCADE,
        related_name='sales_orders',
    )
    order_number = models.CharField(max_length=40)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)

    customer_name = models.CharField(max_length=180)
    customer_email = models.EmailField(blank=True)
    customer_phone = models.CharField(max_length=40, blank=True)

    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sales_orders_created',
    )

    class Meta:
        db_table = 'sales_orders'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['business', 'order_number'],
                name='sales_order_unique_number_per_business',
            ),
            models.CheckConstraint(check=Q(subtotal__gte=0), name='sales_order_subtotal_non_negative'),
            models.CheckConstraint(check=Q(tax_total__gte=0), name='sales_order_tax_non_negative'),
            models.CheckConstraint(check=Q(total__gte=0), name='sales_order_total_non_negative'),
        ]
        indexes = [
            models.Index(fields=['business', 'status', '-created_at']),
        ]

    def _generate_order_number(self):
        prefix = self.business.slug.upper().replace('-', '')[:6] or 'ORDER'
        count = SalesOrder.objects.filter(business=self.business).count() + 1
        return f"{prefix}-{count:06d}"

    def clean(self):
        if not self.business_id:
            raise ValidationError('Order must belong to a business.')

        expected_total = (self.subtotal or Decimal('0')) + (self.tax_total or Decimal('0'))
        if self.total != expected_total:
            raise ValidationError('Order total must be equal to subtotal + tax_total.')

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self._generate_order_number()
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.business.name} - {self.order_number}"


class SalesOrderLine(BaseModel):
    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.CASCADE,
        related_name='lines',
    )
    item = models.ForeignKey(
        CatalogItem,
        on_delete=models.PROTECT,
        related_name='order_lines',
    )

    item_name_snapshot = models.CharField(max_length=180)
    sku_snapshot = models.CharField(max_length=80, blank=True)

    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'sales_order_lines'
        constraints = [
            models.CheckConstraint(check=Q(quantity__gt=0), name='sales_order_line_quantity_positive'),
            models.CheckConstraint(check=Q(unit_price__gte=0), name='sales_order_line_unit_price_non_negative'),
            models.CheckConstraint(check=Q(line_total__gte=0), name='sales_order_line_total_non_negative'),
        ]
        indexes = [
            models.Index(fields=['order']),
            models.Index(fields=['item']),
        ]

    def clean(self):
        if self.order.business_id != self.item.business_id:
            raise ValidationError('Order line item must belong to the same business as the order.')

    def save(self, *args, **kwargs):
        if not self.item_name_snapshot:
            self.item_name_snapshot = self.item.name
        if not self.sku_snapshot:
            self.sku_snapshot = self.item.sku
        self.line_total = self.quantity * self.unit_price
        self.full_clean()
        super().save(*args, **kwargs)
