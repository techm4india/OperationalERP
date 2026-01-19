"""
SECTIONS 4, 5, 6: PRODUCTION OPERATIONS
- Production Orders (mrp.production in Odoo)
- Raw Material Consumption (stock.move in Odoo)
- Finished Goods Batch Creation

Transaction-safe manufacturing with full traceability
"""

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from core.models import BaseModel
from products.models import Product, ProductType
from simple_history.models import HistoricalRecords
import logging
import uuid

logger = logging.getLogger('erp')


class ProductionStatus(models.TextChoices):
    """Production order lifecycle states"""
    DRAFT = 'DRAFT', 'Draft'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class QCStatus(models.TextChoices):
    """Quality control status for finished goods"""
    PENDING = 'PENDING', 'Pending QC'
    PASS = 'PASS', 'Pass'
    FAIL = 'FAIL', 'Fail'


class ProductionOrder(BaseModel):
    """
    SECTION 4: PRODUCTION ORDER
    
    Similar to Odoo's mrp.production
    Manages manufacturing orders from planning to completion
    
    Business Rules:
    1. Can only produce FINISHED_GOOD products
    2. Cannot start if raw materials insufficient
    3. Must reserve inventory before starting
    4. State machine enforces proper workflow
    5. Creates finished goods batch on completion
    6. Full transaction safety with rollback on failure
    """
    order_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique production order number (auto-generated)"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='production_orders',
        limit_choices_to={'product_type': ProductType.FINISHED_GOOD},
        help_text="Finished good to be produced"
    )
    
    planned_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Planned production quantity"
    )
    
    actual_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Actual quantity produced"
    )
    
    production_date = models.DateField(
        db_index=True,
        help_text="Planned/Actual production date"
    )
    
    status = models.CharField(
        max_length=20,
        choices=ProductionStatus.choices,
        default=ProductionStatus.DRAFT,
        db_index=True,
        help_text="Current production status"
    )
    
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    remarks = models.TextField(blank=True)
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_production_order'
        verbose_name = 'Production Order'
        verbose_name_plural = 'Production Orders'
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['production_date', 'status']),
            models.Index(fields=['product', 'status']),
        ]
    
    def __str__(self):
        return f"{self.order_number} - {self.product.name} ({self.planned_quantity})"
    
    def save(self, *args, **kwargs):
        """Generate order number if new"""
        if not self.order_number:
            self.order_number = self._generate_order_number()
        
        self.clean()
        super().save(*args, **kwargs)
    
    def _generate_order_number(self):
        """Generate unique production order number"""
        date_part = timezone.now().strftime('%Y%m%d')
        random_part = str(uuid.uuid4())[:8].upper()
        return f"MO-{date_part}-{random_part}"
    
    def clean(self):
        """Validation before save"""
        errors = {}
        
        # Validate product type
        if self.product and self.product.product_type != ProductType.FINISHED_GOOD:
            errors['product'] = "Can only produce finished goods"
        
        # Validate quantities
        if self.planned_quantity <= 0:
            errors['planned_quantity'] = "Planned quantity must be greater than zero"
        
        if self.actual_quantity < 0:
            errors['actual_quantity'] = "Actual quantity cannot be negative"
        
        if errors:
            raise ValidationError(errors)
    
    def can_start(self):
        """
        Check if production can be started
        Validates raw material availability
        
        Returns:
            (bool, str): (can_start, reason)
        """
        if self.status not in [ProductionStatus.DRAFT, ProductionStatus.CONFIRMED]:
            return False, f"Cannot start from {self.get_status_display()} state"
        
        # Check if raw material requirements exist
        requirements = self.raw_material_consumptions.filter(is_deleted=False)
        if not requirements.exists():
            return False, "No raw material requirements defined"
        
        # Check availability of each raw material
        from inventory.models import InventoryStock, StockStatus
        
        for requirement in requirements:
            available_stock = InventoryStock.objects.filter(
                product=requirement.raw_material_product,
                status=StockStatus.AVAILABLE,
                is_deleted=False
            ).aggregate(
                total=models.Sum('available_quantity')
            )['total'] or Decimal('0')
            
            if available_stock < requirement.planned_quantity:
                return False, f"Insufficient stock for {requirement.raw_material_product.name}"
        
        return True, "Can start production"
    
    @transaction.atomic
    def start_production(self, user):
        """
        Start production - reserves raw materials
        
        Process:
        1. Validate can start
        2. Reserve all required raw materials (FEFO)
        3. Update status to IN_PROGRESS
        4. Log audit trail
        
        Raises:
            ValidationError: If cannot start
        """
        can_start, reason = self.can_start()
        if not can_start:
            raise ValidationError(reason)
        
        # Reserve raw materials (First Expiry, First Out)
        from inventory.models import InventoryStock, StockStatus
        
        for requirement in self.raw_material_consumptions.filter(is_deleted=False):
            remaining_to_reserve = requirement.planned_quantity
            
            # Get available batches ordered by expiry date (FEFO)
            available_batches = InventoryStock.objects.filter(
                product=requirement.raw_material_product,
                status=StockStatus.AVAILABLE,
                available_quantity__gt=0,
                is_deleted=False
            ).order_by('expiry_date')
            
            # Reserve from batches
            for batch in available_batches:
                if remaining_to_reserve <= 0:
                    break
                
                reserve_qty = min(remaining_to_reserve, batch.available_quantity)
                batch.reserve_quantity(reserve_qty, production_order=self)
                remaining_to_reserve -= reserve_qty
            
            if remaining_to_reserve > 0:
                # Should not happen if can_start validation passed
                raise ValidationError(
                    f"Failed to reserve sufficient quantity for {requirement.raw_material_product.name}"
                )
        
        # Update status
        self.status = ProductionStatus.IN_PROGRESS
        self.started_at = timezone.now()
        self.save()
        
        logger.info(f"Production order {self.order_number} started by {user.username}")
    
    @transaction.atomic
    def complete_production(self, actual_quantity, user):
        """
        Complete production - consumes raw materials and creates finished goods
        
        Process:
        1. Validate can complete
        2. Consume reserved raw materials
        3. Create finished goods batch
        4. Update status to COMPLETED
        5. Log audit trail
        
        Args:
            actual_quantity: Actual quantity produced
            user: User completing the order
        
        Returns:
            FinishedGoodsBatch: Created finished goods batch
        
        Raises:
            ValidationError: If cannot complete
        """
        if self.status != ProductionStatus.IN_PROGRESS:
            raise ValidationError("Can only complete orders in progress")
        
        if actual_quantity <= 0:
            raise ValidationError("Actual quantity must be greater than zero")
        
        # Consume raw materials
        from inventory.models import InventoryStock
        
        for requirement in self.raw_material_consumptions.filter(is_deleted=False):
            # Calculate proportional consumption based on actual quantity
            consumption_ratio = actual_quantity / self.planned_quantity
            actual_consumption = requirement.planned_quantity * consumption_ratio
            
            # Consume from reserved stock
            remaining_to_consume = actual_consumption
            
            # Get reserved batches for this product
            reserved_batches = InventoryStock.objects.filter(
                product=requirement.raw_material_product,
                reserved_quantity__gt=0,
                is_deleted=False
            ).order_by('expiry_date')
            
            for batch in reserved_batches:
                if remaining_to_consume <= 0:
                    break
                
                consume_qty = min(remaining_to_consume, batch.reserved_quantity)
                batch.consume_quantity(consume_qty, production_order=self)
                remaining_to_consume -= consume_qty
            
            # Update actual consumption in requirement
            requirement.actual_quantity = actual_consumption
            requirement.save()
        
        # Create finished goods batch
        finished_batch = FinishedGoodsBatch.objects.create(
            product=self.product,
            batch_number=self._generate_batch_number(),
            expiry_date=self.product.calculate_expiry_date(self.production_date),
            quantity_produced=actual_quantity,
            production_order=self,
            qc_status=QCStatus.PENDING,
            created_by=user
        )
        
        # Update production order
        self.actual_quantity = actual_quantity
        self.status = ProductionStatus.COMPLETED
        self.completed_at = timezone.now()
        self.save()
        
        logger.info(f"Production order {self.order_number} completed by {user.username}")
        
        return finished_batch
    
    def _generate_batch_number(self):
        """Generate batch number for finished goods"""
        date_part = self.production_date.strftime('%Y%m%d')
        random_part = str(uuid.uuid4())[:6].upper()
        return f"FG-{date_part}-{random_part}"
    
    @transaction.atomic
    def cancel_production(self, user, reason=""):
        """
        Cancel production order - releases reserved materials
        """
        if self.status == ProductionStatus.COMPLETED:
            raise ValidationError("Cannot cancel completed production")
        
        # Release any reserved materials
        if self.status == ProductionStatus.IN_PROGRESS:
            from inventory.models import InventoryStock
            
            for requirement in self.raw_material_consumptions.filter(is_deleted=False):
                reserved_batches = InventoryStock.objects.filter(
                    product=requirement.raw_material_product,
                    reserved_quantity__gt=0,
                    is_deleted=False
                )
                
                for batch in reserved_batches:
                    if batch.reserved_quantity > 0:
                        batch.release_reservation(batch.reserved_quantity)
        
        self.status = ProductionStatus.CANCELLED
        self.remarks += f"\nCancelled by {user.username}: {reason}"
        self.save()
        
        logger.info(f"Production order {self.order_number} cancelled by {user.username}")


class ProductionConsumption(BaseModel):
    """
    SECTION 5: RAW MATERIAL CONSUMPTION
    
    Bill of Materials (BOM) line items
    Tracks raw material requirements and actual consumption per production order
    
    Similar to Odoo's mrp.bom.line + stock.move
    """
    production_order = models.ForeignKey(
        ProductionOrder,
        on_delete=models.CASCADE,
        related_name='raw_material_consumptions',
        help_text="Parent production order"
    )
    
    raw_material_product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='production_consumptions',
        limit_choices_to={'product_type': ProductType.RAW_MATERIAL},
        help_text="Raw material to be consumed"
    )
    
    batch_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="Specific batch to consume (if tracking required)"
    )
    
    planned_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Planned consumption quantity"
    )
    
    actual_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Actual quantity consumed"
    )
    
    wastage_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Wastage/scrap quantity"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_production_consumption'
        verbose_name = 'Production Consumption'
        verbose_name_plural = 'Production Consumptions'
        indexes = [
            models.Index(fields=['production_order', 'raw_material_product']),
        ]
    
    def __str__(self):
        return f"{self.production_order.order_number} - {self.raw_material_product.name}"
    
    def clean(self):
        """Validation"""
        errors = {}
        
        if self.raw_material_product and self.raw_material_product.product_type != ProductType.RAW_MATERIAL:
            errors['raw_material_product'] = "Must be a raw material"
        
        if self.planned_quantity <= 0:
            errors['planned_quantity'] = "Planned quantity must be greater than zero"
        
        if self.actual_quantity < 0:
            errors['actual_quantity'] = "Actual quantity cannot be negative"
        
        if self.wastage_quantity < 0:
            errors['wastage_quantity'] = "Wastage cannot be negative"
        
        if errors:
            raise ValidationError(errors)
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class FinishedGoodsBatch(BaseModel):
    """
    SECTION 6: FINISHED GOODS CREATION
    
    Finished goods inventory with batch tracking and QC status
    Created automatically on production completion
    
    Business Rules:
    1. Cannot be used until QC PASS
    2. Full traceability to raw material batches
    3. Auto-calculated expiry based on shelf life
    4. Immutable once QC is done
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='finished_goods_batches',
        limit_choices_to={'product_type': ProductType.FINISHED_GOOD}
    )
    
    batch_number = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique batch number for finished goods"
    )
    
    expiry_date = models.DateField(
        db_index=True,
        help_text="Calculated from production date + shelf life"
    )
    
    quantity_produced = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Quantity produced in this batch"
    )
    
    available_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Quantity available for dispatch (after QC pass)"
    )
    
    production_order = models.ForeignKey(
        ProductionOrder,
        on_delete=models.PROTECT,
        related_name='finished_goods_batches',
        help_text="Source production order"
    )
    
    qc_status = models.CharField(
        max_length=20,
        choices=QCStatus.choices,
        default=QCStatus.PENDING,
        db_index=True,
        help_text="Quality control status"
    )
    
    qc_completed_at = models.DateTimeField(null=True, blank=True)
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_finished_goods_batch'
        verbose_name = 'Finished Goods Batch'
        verbose_name_plural = 'Finished Goods Batches'
        indexes = [
            models.Index(fields=['product', 'qc_status']),
            models.Index(fields=['expiry_date']),
        ]
    
    def __str__(self):
        return f"{self.product.name} - Batch {self.batch_number}"
    
    def clean(self):
        """Validation"""
        errors = {}
        
        if self.product and self.product.product_type != ProductType.FINISHED_GOOD:
            errors['product'] = "Must be a finished good"
        
        if self.quantity_produced <= 0:
            errors['quantity_produced'] = "Quantity must be greater than zero"
        
        if errors:
            raise ValidationError(errors)
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    @transaction.atomic
    def pass_qc(self, user):
        """
        Mark batch as QC passed - makes inventory available
        """
        if self.qc_status != QCStatus.PENDING:
            raise ValidationError("QC already completed")
        
        self.qc_status = QCStatus.PASS
        self.available_quantity = self.quantity_produced
        self.qc_completed_at = timezone.now()
        self.save()
        
        logger.info(f"Batch {self.batch_number} passed QC by {user.username}")
    
    @transaction.atomic
    def fail_qc(self, user, reason=""):
        """
        Mark batch as QC failed - blocks inventory
        """
        if self.qc_status != QCStatus.PENDING:
            raise ValidationError("QC already completed")
        
        self.qc_status = QCStatus.FAIL
        self.available_quantity = 0
        self.qc_completed_at = timezone.now()
        self.save()
        
        logger.info(f"Batch {self.batch_number} failed QC by {user.username}: {reason}")
    
    def get_traceability_info(self):
        """
        Get full traceability from raw materials to finished goods
        Returns dict with raw material batches used
        """
        consumptions = self.production_order.raw_material_consumptions.filter(
            is_deleted=False
        ).select_related('raw_material_product')
        
        traceability = {
            'production_order': self.production_order.order_number,
            'production_date': str(self.production_order.production_date),
            'raw_materials': []
        }
        
        for consumption in consumptions:
            traceability['raw_materials'].append({
                'product': consumption.raw_material_product.name,
                'planned_qty': float(consumption.planned_quantity),
                'actual_qty': float(consumption.actual_quantity),
                'wastage_qty': float(consumption.wastage_quantity)
            })
        
        return traceability
