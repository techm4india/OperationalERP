"""
PHASE 3: OPERATIONAL WORKFLOWS FOR FROZEN FOOD MANUFACTURING

Models for real frozen food operations:
- Dispatch Management
- Tally Integration Queue
- BOM Templates (Product-specific)
- Stock Movement Ledger
- Batch Traceability

Company: V H Agro Foods type operations
Products: Frozen Baby Corn, Sweet Corn, French Fries, Spring Rolls, Samosas, Mixed Vegetables
"""

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from core.models import BaseModel
from products.models import Product, ProductType
from production.models import FinishedGoodsBatch, ProductionOrder
from simple_history.models import HistoricalRecords
import json
import uuid
import logging

logger = logging.getLogger('erp')


class StorageType(models.TextChoices):
    """Storage location types for frozen food"""
    COLD_STORAGE_A = 'COLD_STORAGE_A', 'Cold Storage A'
    COLD_STORAGE_B = 'COLD_STORAGE_B', 'Cold Storage B'
    FREEZER_1 = 'FREEZER_1', 'Freezer 1'
    FREEZER_2 = 'FREEZER_2', 'Freezer 2'
    NORMAL_WAREHOUSE = 'NORMAL_WAREHOUSE', 'Normal Warehouse'
    PACKAGING_AREA = 'PACKAGING_AREA', 'Packaging Area'


class DispatchStatus(models.TextChoices):
    """Dispatch order lifecycle"""
    DRAFT = 'DRAFT', 'Draft'
    APPROVED = 'APPROVED', 'Approved'
    RESERVED = 'RESERVED', 'Reserved'
    PACKED = 'PACKED', 'Packed'
    DISPATCHED = 'DISPATCHED', 'Dispatched'
    CANCELLED = 'CANCELLED', 'Cancelled'


class TallySyncStatus(models.TextChoices):
    """Tally synchronization status"""
    PENDING = 'PENDING', 'Pending'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    SUCCESS = 'SUCCESS', 'Success'
    FAILED = 'FAILED', 'Failed'
    MANUAL_REVIEW = 'MANUAL_REVIEW', 'Manual Review Required'


class TallyEventType(models.TextChoices):
    """Types of events to sync with Tally"""
    PURCHASE = 'PURCHASE', 'Purchase / Goods Receipt'
    SALES = 'SALES', 'Sales / Dispatch'
    STOCK_JOURNAL = 'STOCK_JOURNAL', 'Stock Journal'
    PRODUCTION = 'PRODUCTION', 'Production Entry'


class BOMTemplate(BaseModel):
    """
    Bill of Materials Template for Frozen Food Products
    
    Product-specific BOM for:
    - Frozen Baby Corn
    - Frozen Sweet Corn
    - Frozen French Fries
    - Frozen Spring Rolls
    - Frozen Samosas
    - Frozen Mixed Vegetables
    
    Includes REALITY: Yield loss, wastage factors
    """
    finished_product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='bom_templates',
        limit_choices_to={'product_type': ProductType.FINISHED_GOOD},
        help_text="Finished frozen food product"
    )
    
    name = models.CharField(
        max_length=200,
        help_text="BOM name (e.g., 'Frozen Baby Corn - Standard Recipe')"
    )
    
    version = models.CharField(
        max_length=50,
        default='1.0',
        help_text="BOM version for recipe changes"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Only active BOMs can be used in production"
    )
    
    # Yield factors for frozen food reality
    expected_yield_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('85.00'),
        help_text="Expected yield % (frozen food loses weight during processing)"
    )
    
    notes = models.TextField(
        blank=True,
        help_text="Processing notes, special instructions"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_bom_template'
        verbose_name = 'BOM Template'
        verbose_name_plural = 'BOM Templates'
        indexes = [
            models.Index(fields=['finished_product', 'is_active']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['finished_product', 'version'],
                condition=models.Q(is_deleted=False),
                name='unique_bom_version_active'
            )
        ]
    
    def __str__(self):
        return f"{self.name} v{self.version}"
    
    def get_total_input_quantity(self, output_quantity):
        """
        Calculate total raw material input needed for desired output
        Accounts for yield loss
        
        Example:
        - Want 100kg frozen baby corn output
        - Yield is 85%
        - Need: 100 / 0.85 = 117.65kg fresh baby corn input
        """
        if self.expected_yield_percentage <= 0:
            raise ValidationError("Expected yield percentage must be greater than 0")
        
        yield_factor = self.expected_yield_percentage / Decimal('100')
        input_quantity = output_quantity / yield_factor
        
        return input_quantity


class BOMLine(BaseModel):
    """
    BOM Line Item - Raw materials required per finished product
    
    Example for Frozen Baby Corn:
    - Fresh Baby Corn: 1.18 kg (includes 15% loss)
    - Salt: 0.01 kg
    - Packaging Pouch: 1 unit
    """
    bom_template = models.ForeignKey(
        BOMTemplate,
        on_delete=models.CASCADE,
        related_name='bom_lines',
        help_text="Parent BOM template"
    )
    
    raw_material = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='bom_line_usage',
        limit_choices_to={'product_type': ProductType.RAW_MATERIAL},
        help_text="Raw material required"
    )
    
    quantity_per_unit = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        help_text="Quantity of raw material per unit of finished product"
    )
    
    wastage_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Expected wastage % for this material (cutting loss, moisture loss)"
    )
    
    is_optional = models.BooleanField(
        default=False,
        help_text="Optional ingredient (e.g., spice variants)"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_bom_line'
        verbose_name = 'BOM Line'
        verbose_name_plural = 'BOM Lines'
        indexes = [
            models.Index(fields=['bom_template', 'raw_material']),
        ]
    
    def __str__(self):
        return f"{self.bom_template.name} - {self.raw_material.name}"
    
    def calculate_required_quantity(self, finished_quantity):
        """
        Calculate raw material quantity needed for production
        Includes wastage factor
        """
        base_quantity = self.quantity_per_unit * finished_quantity
        wastage_factor = Decimal('1') + (self.wastage_percentage / Decimal('100'))
        total_quantity = base_quantity * wastage_factor
        
        return total_quantity


class DispatchOrder(BaseModel):
    """
    Dispatch Order for Frozen Food Products
    
    WORKFLOW:
    DRAFT → APPROVED → RESERVED → PACKED → DISPATCHED
    
    Integrates with Tally for SALES voucher generation
    """
    dispatch_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Auto-generated dispatch number (DO-YYYYMMDD-XXXX)"
    )
    
    customer_name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Customer/Dealer name (matches Tally ledger)"
    )
    
    customer_address = models.TextField(
        help_text="Delivery address"
    )
    
    dispatch_date = models.DateField(
        db_index=True,
        help_text="Planned/Actual dispatch date"
    )
    
    status = models.CharField(
        max_length=20,
        choices=DispatchStatus.choices,
        default=DispatchStatus.DRAFT,
        db_index=True,
        help_text="Current dispatch status"
    )
    
    vehicle_number = models.CharField(
        max_length=50,
        blank=True,
        help_text="Transport vehicle number"
    )
    
    driver_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Driver name"
    )
    
    driver_phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Driver contact"
    )
    
    remarks = models.TextField(blank=True)
    
    # Approval tracking
    approved_by = models.ForeignKey(
        'core.User',
        on_delete=models.PROTECT,
        related_name='approved_dispatches',
        null=True,
        blank=True,
        help_text="Manager who approved dispatch"
    )
    
    approved_at = models.DateTimeField(null=True, blank=True)
    
    dispatched_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Actual dispatch timestamp"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_dispatch_order'
        verbose_name = 'Dispatch Order'
        verbose_name_plural = 'Dispatch Orders'
        indexes = [
            models.Index(fields=['dispatch_date', 'status']),
            models.Index(fields=['customer_name']),
        ]
    
    def __str__(self):
        return f"{self.dispatch_number} - {self.customer_name}"
    
    def save(self, *args, **kwargs):
        """Generate dispatch number if new"""
        if not self.dispatch_number:
            self.dispatch_number = self._generate_dispatch_number()
        super().save(*args, **kwargs)
    
    def _generate_dispatch_number(self):
        """Generate unique dispatch number"""
        date_part = timezone.now().strftime('%Y%m%d')
        random_part = str(uuid.uuid4())[:8].upper()
        return f"DO-{date_part}-{random_part}"
    
    @transaction.atomic
    def approve(self, user):
        """
        Approve dispatch (MANAGER only)
        Moves to APPROVED status
        """
        if self.status != DispatchStatus.DRAFT:
            raise ValidationError("Can only approve DRAFT dispatches")
        
        if not user.role == 'MANAGER' and not user.role == 'ADMIN':
            raise ValidationError("Only managers can approve dispatches")
        
        self.status = DispatchStatus.APPROVED
        self.approved_by = user
        self.approved_at = timezone.now()
        self.save()
        
        logger.info(f"Dispatch {self.dispatch_number} approved by {user.username}")
    
    @transaction.atomic
    def reserve_stock(self):
        """
        Reserve inventory for dispatch (FEFO logic)
        Moves to RESERVED status
        """
        if self.status != DispatchStatus.APPROVED:
            raise ValidationError("Can only reserve APPROVED dispatches")
        
        # Reserve stock for each line item
        for line in self.dispatch_lines.filter(is_deleted=False):
            line.reserve_from_inventory()
        
        self.status = DispatchStatus.RESERVED
        self.save()
        
        logger.info(f"Stock reserved for dispatch {self.dispatch_number}")
    
    @transaction.atomic
    def mark_dispatched(self, user):
        """
        Mark as dispatched and trigger Tally sync
        Moves to DISPATCHED status
        """
        if self.status not in [DispatchStatus.RESERVED, DispatchStatus.PACKED]:
            raise ValidationError("Can only dispatch RESERVED or PACKED orders")
        
        # Consume reserved stock
        for line in self.dispatch_lines.filter(is_deleted=False):
            line.consume_reserved_stock()
        
        self.status = DispatchStatus.DISPATCHED
        self.dispatched_at = timezone.now()
        self.save()
        
        # Create Tally sync entry
        self._create_tally_sales_entry()
        
        logger.info(f"Dispatch {self.dispatch_number} completed")
    
    def _create_tally_sales_entry(self):
        """Create Tally SALES voucher entry"""
        from .services import TallyIntegrationService
        
        payload = {
            'dispatch_number': self.dispatch_number,
            'customer_name': self.customer_name,
            'dispatch_date': str(self.dispatch_date),
            'items': []
        }
        
        for line in self.dispatch_lines.filter(is_deleted=False):
            payload['items'].append({
                'product_name': line.finished_batch.product.name,
                'batch_number': line.finished_batch.batch_number,
                'quantity': float(line.quantity_dispatched),
                'unit': line.finished_batch.product.unit_of_measure,
                'rate': float(line.rate) if line.rate else 0,
                'godown': line.storage_location
            })
        
        TallyIntegrationService.create_sync_entry(
            event_type=TallyEventType.SALES,
            erp_reference_id=str(self.id),
            reference_number=self.dispatch_number,
            payload=payload
        )


class DispatchLine(BaseModel):
    """
    Dispatch Line Item - Finished goods being dispatched
    
    Tracks:
    - Which batch
    - Quantity
    - Storage location
    - Rate (for Tally)
    """
    dispatch_order = models.ForeignKey(
        DispatchOrder,
        on_delete=models.CASCADE,
        related_name='dispatch_lines',
        help_text="Parent dispatch order"
    )
    
    finished_batch = models.ForeignKey(
        FinishedGoodsBatch,
        on_delete=models.PROTECT,
        related_name='dispatch_lines',
        help_text="Finished goods batch to dispatch"
    )
    
    quantity_dispatched = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Quantity to dispatch"
    )
    
    rate = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Rate per unit (for Tally reference only, NOT for GST calculation)"
    )
    
    storage_location = models.CharField(
        max_length=100,
        help_text="Cold storage / Freezer location"
    )
    
    reserved_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        help_text="Quantity reserved from inventory"
    )
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_dispatch_line'
        verbose_name = 'Dispatch Line'
        verbose_name_plural = 'Dispatch Lines'
        indexes = [
            models.Index(fields=['dispatch_order', 'finished_batch']),
        ]
    
    def __str__(self):
        return f"{self.dispatch_order.dispatch_number} - {self.finished_batch.batch_number}"
    
    def clean(self):
        """Validation before save"""
        errors = {}
        
        # Check batch is QC passed
        if self.finished_batch:
            from production.models import QCStatus
            if self.finished_batch.qc_status != QCStatus.PASS:
                errors['finished_batch'] = "Can only dispatch QC passed batches"
        
        # Check quantity available
        if self.finished_batch and self.quantity_dispatched > self.finished_batch.available_quantity:
            errors['quantity_dispatched'] = f"Insufficient quantity. Available: {self.finished_batch.available_quantity}"
        
        if errors:
            raise ValidationError(errors)
    
    @transaction.atomic
    def reserve_from_inventory(self):
        """
        Reserve quantity from finished goods batch
        Called during dispatch approval
        """
        self.clean()
        
        # Reserve from finished batch
        if self.quantity_dispatched > self.finished_batch.available_quantity:
            raise ValidationError("Insufficient available quantity")
        
        self.finished_batch.available_quantity -= self.quantity_dispatched
        self.finished_batch.save()
        
        self.reserved_quantity = self.quantity_dispatched
        self.save()
        
        logger.info(f"Reserved {self.quantity_dispatched} from batch {self.finished_batch.batch_number}")
    
    @transaction.atomic
    def consume_reserved_stock(self):
        """
        Consume reserved stock on actual dispatch
        Called during dispatch completion
        """
        if self.reserved_quantity <= 0:
            raise ValidationError("No reserved quantity to consume")
        
        # Stock already deducted during reservation
        # Just log the movement
        StockMovementLedger.objects.create(
            product=self.finished_batch.product,
            batch_number=self.finished_batch.batch_number,
            movement_type='DISPATCH',
            quantity=-self.quantity_dispatched,
            reference_type='DispatchOrder',
            reference_id=self.dispatch_order.id,
            reference_number=self.dispatch_order.dispatch_number,
            created_by=self.dispatch_order.created_by
        )
        
        logger.info(f"Consumed {self.reserved_quantity} from batch {self.finished_batch.batch_number}")


class TallySyncQueue(models.Model):
    """
    Tally Integration Queue
    
    Async queue for pushing operational events to Tally
    
    ERP generates operational truth
    Tally records financial truth
    
    NO GST calculation in ERP
    NO accounting logic in ERP
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    event_type = models.CharField(
        max_length=20,
        choices=TallyEventType.choices,
        db_index=True,
        help_text="Type of Tally voucher to create"
    )
    
    erp_reference_id = models.UUIDField(
        db_index=True,
        help_text="ERP record ID (DispatchOrder, RawMaterialReceipt, etc.)"
    )
    
    reference_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Human-readable reference (DO-XXX, RMR-XXX)"
    )
    
    payload = models.JSONField(
        help_text="Data to sync to Tally (JSON format)"
    )
    
    xml_payload = models.TextField(
        blank=True,
        help_text="Generated Tally XML (if using XML import)"
    )
    
    status = models.CharField(
        max_length=20,
        choices=TallySyncStatus.choices,
        default=TallySyncStatus.PENDING,
        db_index=True,
        help_text="Sync status"
    )
    
    retry_count = models.IntegerField(
        default=0,
        help_text="Number of retry attempts"
    )
    
    max_retries = models.IntegerField(
        default=3,
        help_text="Maximum retry attempts before manual review"
    )
    
    error_message = models.TextField(
        blank=True,
        help_text="Error details if sync failed"
    )
    
    tally_voucher_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="Tally voucher number (if successful)"
    )
    
    synced_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp of successful sync"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'erp_tally_sync_queue'
        verbose_name = 'Tally Sync Queue'
        verbose_name_plural = 'Tally Sync Queue'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['event_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.get_event_type_display()} - {self.reference_number} - {self.get_status_display()}"
    
    def mark_success(self, tally_voucher_number=''):
        """Mark sync as successful"""
        self.status = TallySyncStatus.SUCCESS
        self.tally_voucher_number = tally_voucher_number
        self.synced_at = timezone.now()
        self.error_message = ''
        self.save()
    
    def mark_failed(self, error_message):
        """Mark sync as failed and increment retry count"""
        self.retry_count += 1
        self.error_message = error_message
        
        if self.retry_count >= self.max_retries:
            self.status = TallySyncStatus.MANUAL_REVIEW
        else:
            self.status = TallySyncStatus.FAILED
        
        self.save()


class StockMovementLedger(BaseModel):
    """
    Stock Movement Ledger - Complete audit trail
    
    Records ALL stock movements:
    - Receipt
    - Production consumption
    - Production output
    - Dispatch
    - Adjustments
    
    Immutable audit trail for compliance
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='stock_movements',
        help_text="Product moved"
    )
    
    batch_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Batch/Lot number"
    )
    
    movement_type = models.CharField(
        max_length=50,
        choices=[
            ('RECEIPT', 'Receipt'),
            ('PRODUCTION_CONSUMPTION', 'Production Consumption'),
            ('PRODUCTION_OUTPUT', 'Production Output'),
            ('DISPATCH', 'Dispatch'),
            ('ADJUSTMENT', 'Adjustment'),
            ('WASTAGE', 'Wastage'),
        ],
        db_index=True,
        help_text="Type of stock movement"
    )
    
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        help_text="Quantity moved (positive for inward, negative for outward)"
    )
    
    reference_type = models.CharField(
        max_length=100,
        help_text="Reference model name (RawMaterialReceipt, DispatchOrder, etc.)"
    )
    
    reference_id = models.UUIDField(
        help_text="Reference record ID"
    )
    
    reference_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Human-readable reference number"
    )
    
    remarks = models.TextField(blank=True)
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_stock_movement_ledger'
        verbose_name = 'Stock Movement'
        verbose_name_plural = 'Stock Movements'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product', 'batch_number']),
            models.Index(fields=['movement_type', 'created_at']),
            models.Index(fields=['reference_type', 'reference_id']),
        ]
    
    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} - {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Movement ledger is append-only"""
        if self.pk:
            raise ValidationError("Stock movement ledger entries cannot be modified")
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """Prevent deletion"""
        raise ValidationError("Stock movement ledger entries cannot be deleted")
