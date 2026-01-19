"""
SECTIONS 2 & 3: RAW MATERIAL INTAKE & INVENTORY STOCK
Similar to Odoo's stock.picking (incoming) and stock.quant
Transaction-safe stock management with batch/lot tracking
"""

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from core.models import BaseModel
from products.models import Product, ProductType
from simple_history.models import HistoricalRecords
import logging

logger = logging.getLogger('erp')


class StockStatus(models.TextChoices):
    """Stock availability status"""
    AVAILABLE = 'AVAILABLE', 'Available'
    RESERVED = 'RESERVED', 'Reserved'
    BLOCKED = 'BLOCKED', 'Blocked'
    EXPIRED = 'EXPIRED', 'Expired'


class RawMaterialReceipt(BaseModel):
    """
    SECTION 2: RAW MATERIAL INTAKE (GOODS RECEIPT)
    
    Similar to Odoo's stock.picking (type='incoming')
    Records incoming raw material shipments from suppliers
    
    Business Rules:
    1. Only RAW_MATERIAL products allowed
    2. Batch number must be unique per product
    3. Expiry date must be in future
    4. Quantity must be > 0
    5. On save, automatically creates/updates InventoryStock
    6. Transaction-safe: rollback on any failure
    """
    supplier_name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Supplier name (supplier master would be separate in full ERP)"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='raw_material_receipts',
        limit_choices_to={'product_type': ProductType.RAW_MATERIAL},
        help_text="Product must be a raw material"
    )
    
    batch_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Unique batch/lot number from supplier"
    )
    
    expiry_date = models.DateField(
        db_index=True,
        help_text="Expiry date of the batch"
    )
    
    quantity_received = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Quantity received in product's unit of measure"
    )
    
    unit_of_measure = models.CharField(
        max_length=10,
        help_text="Unit of measure (copied from product for reference)"
    )
    
    storage_location = models.CharField(
        max_length=100,
        help_text="Physical storage location (e.g., 'Warehouse-A-Rack-5')"
    )
    
    received_date = models.DateField(
        default=timezone.now,
        db_index=True,
        help_text="Date of receipt"
    )
    
    reference_document = models.CharField(
        max_length=200,
        blank=True,
        help_text="Purchase order or invoice reference"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_raw_material_receipt'
        verbose_name = 'Raw Material Receipt'
        verbose_name_plural = 'Raw Material Receipts'
        indexes = [
            models.Index(fields=['product', 'batch_number']),
            models.Index(fields=['received_date']),
            models.Index(fields=['expiry_date']),
        ]
        # Unique constraint: product + batch_number
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'batch_number'],
                condition=models.Q(is_deleted=False),
                name='unique_product_batch_active'
            )
        ]
    
    def __str__(self):
        return f"{self.product.name} - Batch {self.batch_number} - {self.quantity_received} {self.unit_of_measure}"
    
    def clean(self):
        """
        Comprehensive validation before save
        Critical for data integrity
        """
        errors = {}
        
        # Validate product type
        if self.product and self.product.product_type != ProductType.RAW_MATERIAL:
            errors['product'] = "Only raw materials can be received through this process"
        
        # Validate expiry date is in future
        if self.expiry_date and self.expiry_date <= timezone.now().date():
            errors['expiry_date'] = "Expiry date must be in the future"
        
        # Validate quantity
        if self.quantity_received <= 0:
            errors['quantity_received'] = "Quantity must be greater than zero"
        
        # Validate batch number format
        if not self.batch_number or len(self.batch_number.strip()) < 3:
            errors['batch_number'] = "Batch number must be at least 3 characters"
        
        # Check batch uniqueness for this product
        if self.product and self.batch_number:
            existing = RawMaterialReceipt.objects.filter(
                product=self.product,
                batch_number=self.batch_number,
                is_deleted=False
            ).exclude(id=self.id)
            
            if existing.exists():
                errors['batch_number'] = f"Batch {self.batch_number} already exists for this product"
        
        if errors:
            raise ValidationError(errors)
    
    @transaction.atomic
    def save(self, *args, **kwargs):
        """
        Transaction-safe save with automatic inventory update
        
        Process:
        1. Validate data
        2. Save receipt record
        3. Create/Update inventory stock
        4. Log audit trail
        
        If any step fails, entire transaction is rolled back
        """
        # Set unit of measure from product
        if self.product:
            self.unit_of_measure = self.product.unit_of_measure
        
        # Validate
        self.clean()
        
        # Check if this is a new receipt
        is_new = self.pk is None
        
        # Save receipt record
        super().save(*args, **kwargs)
        
        # Update inventory stock (transaction-safe)
        if is_new:
            self._create_inventory_stock()
            logger.info(f"Raw material receipt created: {self}")
        
    def _create_inventory_stock(self):
        """
        Create inventory stock entry for this receipt
        Called within transaction
        """
        InventoryStock.objects.create(
            product=self.product,
            batch_number=self.batch_number,
            expiry_date=self.expiry_date,
            available_quantity=self.quantity_received,
            reserved_quantity=Decimal('0'),
            storage_location=self.storage_location,
            status=StockStatus.AVAILABLE,
            created_by=self.created_by
        )
        
        logger.info(f"Inventory stock created for batch {self.batch_number}")


class InventoryStock(BaseModel):
    """
    SECTION 3: INVENTORY STOCK (REAL-TIME)
    
    Similar to Odoo's stock.quant + stock.production.lot
    Real-time inventory with batch/lot tracking
    
    Business Rules:
    1. Negative stock NOT allowed (enforced at DB level)
    2. Expired batches auto-flagged by background job
    3. Reserved quantity cannot exceed available
    4. Status updates automatically based on conditions
    5. All stock movements are audit-logged
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='inventory_stocks',
        help_text="Product reference"
    )
    
    batch_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Batch/Lot number for traceability"
    )
    
    expiry_date = models.DateField(
        db_index=True,
        help_text="Expiry date of this batch"
    )
    
    available_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Quantity available for use"
    )
    
    reserved_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Quantity reserved for production orders"
    )
    
    storage_location = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Physical storage location"
    )
    
    status = models.CharField(
        max_length=20,
        choices=StockStatus.choices,
        default=StockStatus.AVAILABLE,
        db_index=True,
        help_text="Stock availability status"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_inventory_stock'
        verbose_name = 'Inventory Stock'
        verbose_name_plural = 'Inventory Stocks'
        indexes = [
            models.Index(fields=['product', 'status']),
            models.Index(fields=['batch_number']),
            models.Index(fields=['expiry_date', 'status']),
        ]
        constraints = [
            # Unique constraint: product + batch_number
            models.UniqueConstraint(
                fields=['product', 'batch_number'],
                condition=models.Q(is_deleted=False),
                name='unique_inventory_product_batch'
            ),
            # Check constraint: negative stock not allowed
            models.CheckConstraint(
                check=models.Q(available_quantity__gte=0),
                name='no_negative_available_stock'
            ),
            models.CheckConstraint(
                check=models.Q(reserved_quantity__gte=0),
                name='no_negative_reserved_stock'
            ),
        ]
    
    def __str__(self):
        return f"{self.product.name} - Batch {self.batch_number} - {self.available_quantity} available"
    
    def clean(self):
        """Validation before save"""
        errors = {}
        
        # Validate quantities
        if self.available_quantity < 0:
            errors['available_quantity'] = "Available quantity cannot be negative"
        
        if self.reserved_quantity < 0:
            errors['reserved_quantity'] = "Reserved quantity cannot be negative"
        
        if self.reserved_quantity > (self.available_quantity + self.reserved_quantity):
            errors['reserved_quantity'] = "Reserved quantity cannot exceed total stock"
        
        if errors:
            raise ValidationError(errors)
    
    def save(self, *args, **kwargs):
        """
        Save with automatic status updates
        """
        self.clean()
        
        # Auto-update status based on conditions
        self._update_status()
        
        super().save(*args, **kwargs)
    
    def _update_status(self):
        """
        Automatically update status based on business rules
        1. Check if expired
        2. Check if available
        3. Check if blocked
        """
        if self.expiry_date < timezone.now().date():
            self.status = StockStatus.EXPIRED
        elif self.available_quantity == 0:
            if self.reserved_quantity > 0:
                self.status = StockStatus.RESERVED
        elif self.status == StockStatus.EXPIRED:
            # Once expired, stays expired even if date changes
            pass
        elif self.status != StockStatus.BLOCKED:
            # If not explicitly blocked, mark as available
            if self.available_quantity > 0:
                self.status = StockStatus.AVAILABLE
    
    @transaction.atomic
    def reserve_quantity(self, quantity, production_order=None):
        """
        Reserve stock for production
        
        Args:
            quantity: Quantity to reserve
            production_order: Reference to production order
        
        Raises:
            ValidationError: If insufficient stock
        """
        if quantity <= 0:
            raise ValidationError("Reserve quantity must be positive")
        
        if quantity > self.available_quantity:
            raise ValidationError(
                f"Insufficient stock. Available: {self.available_quantity}, Requested: {quantity}"
            )
        
        # Move from available to reserved
        self.available_quantity -= quantity
        self.reserved_quantity += quantity
        self.save()
        
        logger.info(f"Reserved {quantity} from batch {self.batch_number} for production")
    
    @transaction.atomic
    def consume_quantity(self, quantity, production_order=None):
        """
        Consume stock from reserved quantity
        
        Args:
            quantity: Quantity to consume
            production_order: Reference to production order
        
        Raises:
            ValidationError: If insufficient reserved stock
        """
        if quantity <= 0:
            raise ValidationError("Consume quantity must be positive")
        
        if quantity > self.reserved_quantity:
            raise ValidationError(
                f"Insufficient reserved stock. Reserved: {self.reserved_quantity}, Requested: {quantity}"
            )
        
        # Deduct from reserved
        self.reserved_quantity -= quantity
        self.save()
        
        logger.info(f"Consumed {quantity} from batch {self.batch_number}")
    
    @transaction.atomic
    def release_reservation(self, quantity):
        """
        Release reserved stock back to available
        Used when production order is cancelled
        """
        if quantity <= 0:
            raise ValidationError("Release quantity must be positive")
        
        if quantity > self.reserved_quantity:
            raise ValidationError("Cannot release more than reserved")
        
        self.reserved_quantity -= quantity
        self.available_quantity += quantity
        self.save()
        
        logger.info(f"Released {quantity} from batch {self.batch_number}")
    
    def get_total_quantity(self):
        """Get total quantity (available + reserved)"""
        return self.available_quantity + self.reserved_quantity
    
    def is_expired(self):
        """Check if batch is expired"""
        return self.expiry_date < timezone.now().date()
    
    def days_until_expiry(self):
        """Calculate days until expiry"""
        delta = self.expiry_date - timezone.now().date()
        return delta.days
