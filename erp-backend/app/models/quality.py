"""
Quality Models - QC Checks
Quality control checks for finished goods
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import enum

from app.models.base import BaseModel


class QCResult(str, enum.Enum):
    """Quality check result"""
    PASS = "PASS"
    FAIL = "FAIL"


class QualityCheck(BaseModel):
    """
    Quality Checks - Food Safety Gate
    Every finished goods batch MUST pass QC before dispatch
    
    CRITICAL: QC history is IMMUTABLE for audit compliance
    """
    __tablename__ = "quality_checks"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    qc_result = Column(SQLEnum(QCResult), nullable=False, index=True)
    remarks = Column(String(1000), nullable=False)  # Mandatory, especially for failures
    checked_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    checked_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Quality parameters (can be expanded)
    visual_quality = Column(String(50), nullable=True)
    packaging_integrity = Column(String(50), nullable=True)
    weight_compliance = Column(String(50), nullable=True)
    temperature_compliance = Column(String(50), nullable=True)
    
    # Relationships
    product = relationship("Product")
    checked_by = relationship("User")
    
    __table_args__ = (
        Index('ix_qc_product_batch', 'product_id', 'batch_number'),
        Index('ix_qc_result_date', 'qc_result', 'checked_at'),
    )
    
    def is_pass(self):
        return self.qc_result == QCResult.PASS
    
    def is_fail(self):
        return self.qc_result == QCResult.FAIL
