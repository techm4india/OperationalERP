"""
SECTION 1: PRODUCT MASTER (FOUNDATION)
Similar to Odoo's product.product and product.template
This is the single source of truth for all products in the ERP
"""

import uuid
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import BaseModel
from simple_history.models import HistoricalRecords
from datetime import timedelta


class ProductType(models.TextChoices):
    """Product classification for operational flow"""
    RAW_MATERIAL = 'RAW_MATERIAL', 'Raw Material'
    FINISHED_GOOD = 'FINISHED_GOOD', 'Finished Good'


class UnitOfMeasure(models.TextChoices):
    """Standard units for food manufacturing"""
    KG = 'kg', 'Kilogram'
    LITER = 'liter', 'Liter'
    PACKET = 'packet', 'Packet'
    UNIT = 'unit', 'Unit'


class StorageType(models.TextChoices):
    """Storage requirements for inventory management"""
    NORMAL = 'NORMAL', 'Normal Storage'
    COLD_STORAGE = 'COLD_STORAGE', 'Cold Storage'


class Product(BaseModel):
    """
    Unified Product Master - Foundation of entire ERP
    
    Business Rules:
    1. Every inventory/production transaction MUST reference a Product
    2. Product name must be unique to prevent duplicates
    3. Batch/Lot tracking is mandatory (tracking_enabled=True by default)
    4. Shelf life auto-calculates expiry dates for batches
    5. Cannot be deleted if referenced in any transaction
    
    Similar to Odoo's product.product but simplified for MVP
    """
    name = models.CharField(
        max_length=200,
        unique=True,
        db_index=True,
        help_text="Unique product name (e.g., 'Wheat Flour Premium Grade')"
    )
    
    product_type = models.CharField(
        max_length=20,
        choices=ProductType.choices,
        help_text="Classification: Raw Material or Finished Good"
    )
    
    category = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Product category for grouping (e.g., 'Flour', 'Bread', 'Cookies')"
    )
    
    unit_of_measure = models.CharField(
        max_length=10,
        choices=UnitOfMeasure.choices,
        help_text="Primary unit for stock tracking"
    )
    
    shelf_life_days = models.IntegerField(
        help_text="Shelf life in days from production/receipt. Used to auto-calculate expiry."
    )
    
    tracking_enabled = models.BooleanField(
        default=True,
        help_text="Enable batch/lot tracking (mandatory for food manufacturing)"
    )
    
    storage_type = models.CharField(
        max_length=20,
        choices=StorageType.choices,
        default=StorageType.NORMAL,
        help_text="Storage requirement for inventory management"
    )
    
    # Additional fields for operational use
    description = models.TextField(blank=True)
    internal_reference = models.CharField(max_length=50, blank=True, unique=True)
    barcode = models.CharField(max_length=100, blank=True, unique=True, null=True)
    
    # Cost tracking (informational only, not for accounting)
    standard_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Standard cost per unit (for operational reference only)"
    )
    
    # Minimum stock level for alerts
    minimum_stock_level = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        default=0,
        help_text="Minimum stock level before triggering low stock alert"
    )
    
    # Active status
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Inactive products cannot be used in new transactions"
    )
    
    # History tracking for audit
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_product'
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        indexes = [
            models.Index(fields=['product_type', 'is_active']),
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_product_type_display()})"
    
    def clean(self):
        """
        Model-level validation enforced before save
        Critical for data integrity in ERP
        """
        errors = {}
        
        # Shelf life validation
        if self.shelf_life_days <= 0:
            errors['shelf_life_days'] = "Shelf life must be greater than 0 days"
        
        # Storage type validation for food safety
        if self.product_type == ProductType.RAW_MATERIAL:
            if 'milk' in self.name.lower() or 'cream' in self.name.lower():
                if self.storage_type != StorageType.COLD_STORAGE:
                    errors['storage_type'] = "Dairy products must use cold storage"
        
        if errors:
            raise ValidationError(errors)
    
    def save(self, *args, **kwargs):
        """Override save to enforce validation"""
        self.clean()
        super().save(*args, **kwargs)
    
    def calculate_expiry_date(self, production_date=None):
        """
        Calculate expiry date based on shelf life
        Used by RawMaterialReceipt and FinishedGoodsBatch
        
        Args:
            production_date: Date of production/receipt (defaults to today)
        
        Returns:
            Date: Expiry date
        """
        if production_date is None:
            production_date = timezone.now().date()
        
        return production_date + timedelta(days=self.shelf_life_days)
    
    def get_current_stock(self):
        """
        Get current available stock across all batches
        Aggregates InventoryStock.available_quantity
        """
        from inventory.models import InventoryStock, StockStatus
        
        total = self.inventory_stocks.filter(
            status=StockStatus.AVAILABLE,
            is_deleted=False
        ).aggregate(
            total=models.Sum('available_quantity')
        )['total']
        
        return total or 0
    
    def is_below_minimum_stock(self):
        """Check if current stock is below minimum level"""
        return self.get_current_stock() < self.minimum_stock_level
    
    def can_delete(self):
        """
        Check if product can be deleted
        Cannot delete if referenced in any transaction
        """
        # Check inventory stock
        if self.inventory_stocks.filter(is_deleted=False).exists():
            return False, "Product has inventory stock"
        
        # Check raw material receipts
        if self.raw_material_receipts.filter(is_deleted=False).exists():
            return False, "Product has raw material receipts"
        
        # Check production orders
        if self.production_orders.filter(is_deleted=False).exists():
            return False, "Product has production orders"
        
        # Check production consumption
        if self.production_consumptions.filter(is_deleted=False).exists():
            return False, "Product has production consumption records"
        
        return True, "Can be deleted"


class ProductCategory(models.Model):
    """
    Product category master for grouping
    Simplified hierarchy (single level for MVP)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'erp_product_category'
        verbose_name = 'Product Category'
        verbose_name_plural = 'Product Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name
