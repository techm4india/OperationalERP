"""
SECTION 7: QUALITY CHECK
Similar to Odoo's quality.check and quality.point

Immutable QC records with full audit trail
"""

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import BaseModel
from products.models import Product
from production.models import FinishedGoodsBatch, QCStatus
from simple_history.models import HistoricalRecords
import logging

logger = logging.getLogger('erp')


class QCResult(models.TextChoices):
    """Quality check results"""
    PASS = 'PASS', 'Pass'
    FAIL = 'FAIL', 'Fail'


class QualityCheck(BaseModel):
    """
    Quality Check Record
    
    Business Rules:
    1. QC is mandatory before finished goods are available
    2. FAIL result blocks inventory
    3. QC history is immutable (cannot be modified after creation)
    4. Only QC users can perform QC
    5. Full audit trail maintained
    """
    finished_goods_batch = models.ForeignKey(
        FinishedGoodsBatch,
        on_delete=models.PROTECT,
        related_name='quality_checks',
        help_text="Finished goods batch being checked"
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='quality_checks',
        help_text="Product being checked"
    )
    
    batch_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Batch number for reference"
    )
    
    qc_result = models.CharField(
        max_length=10,
        choices=QCResult.choices,
        db_index=True,
        help_text="QC result: Pass or Fail"
    )
    
    remarks = models.TextField(
        help_text="QC remarks and observations"
    )
    
    checked_by = models.ForeignKey(
        'core.User',
        on_delete=models.PROTECT,
        related_name='quality_checks_performed',
        help_text="QC user who performed the check"
    )
    
    checked_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="Timestamp of QC"
    )
    
    # Quality parameters (can be expanded)
    visual_inspection = models.BooleanField(default=False)
    weight_check = models.BooleanField(default=False)
    packaging_check = models.BooleanField(default=False)
    
    # Tracking
    history = HistoricalRecords()
    
    class Meta:
        db_table = 'erp_quality_check'
        verbose_name = 'Quality Check'
        verbose_name_plural = 'Quality Checks'
        indexes = [
            models.Index(fields=['finished_goods_batch']),
            models.Index(fields=['product', 'qc_result']),
            models.Index(fields=['checked_at']),
        ]
    
    def __str__(self):
        return f"QC-{self.batch_number} - {self.get_qc_result_display()}"
    
    def clean(self):
        """Validation"""
        errors = {}
        
        # Ensure batch is in PENDING status
        if self.finished_goods_batch_id:
            if self.finished_goods_batch.qc_status != QCStatus.PENDING:
                errors['finished_goods_batch'] = "QC already completed for this batch"
        
        # Ensure checked_by is a QC user
        if self.checked_by_id and not self.checked_by.can_perform_qc():
            errors['checked_by'] = "Only QC users can perform quality checks"
        
        if errors:
            raise ValidationError(errors)
    
    @transaction.atomic
    def save(self, *args, **kwargs):
        """
        Save QC record and update finished goods batch status
        Immutable after creation
        """
        # Check if this is an update (not allowed)
        if self.pk:
            raise ValidationError("Quality check records cannot be modified")
        
        # Set product and batch number from finished goods batch
        self.product = self.finished_goods_batch.product
        self.batch_number = self.finished_goods_batch.batch_number
        
        # Validate
        self.clean()
        
        # Save QC record
        super().save(*args, **kwargs)
        
        # Update finished goods batch status
        if self.qc_result == QCResult.PASS:
            self.finished_goods_batch.pass_qc(user=self.checked_by)
            logger.info(f"Batch {self.batch_number} passed QC")
        else:
            self.finished_goods_batch.fail_qc(user=self.checked_by, reason=self.remarks)
            logger.info(f"Batch {self.batch_number} failed QC")
    
    def delete(self, *args, **kwargs):
        """Prevent deletion - QC records are immutable"""
        raise ValidationError("Quality check records cannot be deleted")
