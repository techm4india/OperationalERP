"""
Production Models - Manufacturing Orders
Production orders, consumption, finished goods
"""
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum as SQLEnum, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import enum

from app.models.base import BaseModel


class ProductionStatus(str, enum.Enum):
    """Production order status"""
    DRAFT = "DRAFT"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class QCStatus(str, enum.Enum):
    """Quality control status for finished goods"""
    PENDING = "PENDING"
    PASS = "PASS"
    FAIL = "FAIL"


class ProductionOrder(BaseModel):
    """
    Production Orders - Manufacturing
    Similar to Odoo mrp.production
    """
    __tablename__ = "production_orders"
    
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    planned_quantity = Column(Numeric(15, 3), nullable=False)
    actual_quantity = Column(Numeric(15, 3), nullable=True)
    wastage_quantity = Column(Numeric(15, 3), nullable=True, default=0)
    production_date = Column(Date, nullable=False, index=True)
    status = Column(SQLEnum(ProductionStatus), default=ProductionStatus.DRAFT, nullable=False, index=True)
    completed_at = Column(DateTime, nullable=True)
    remarks = Column(String(500), nullable=True)
    
    # Relationships
    product = relationship("Product", backref="production_orders")
    consumption = relationship("ProductionConsumption", back_populates="production_order", cascade="all, delete-orphan")
    finished_goods = relationship("FinishedGoodsBatch", back_populates="production_order")
    
    __table_args__ = (
        CheckConstraint('planned_quantity > 0', name='positive_planned'),
        Index('ix_production_date_status', 'production_date', 'status'),
    )
    
    def calculate_yield_percentage(self):
        """Calculate production yield %"""
        if self.planned_quantity and self.actual_quantity:
            return (self.actual_quantity / self.planned_quantity) * 100
        return None


class ProductionConsumption(BaseModel):
    """
    Raw Material Consumption in Production
    Tracks which batches were used and how much
    """
    __tablename__ = "production_consumption"
    
    production_order_id = Column(UUID(as_uuid=True), ForeignKey("production_orders.id"), nullable=False)
    raw_material_product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    planned_quantity = Column(Numeric(15, 3), nullable=False)
    actual_quantity = Column(Numeric(15, 3), nullable=True)
    wastage_quantity = Column(Numeric(15, 3), nullable=True, default=0)
    
    # Relationships
    production_order = relationship("ProductionOrder", back_populates="consumption")
    raw_material = relationship("Product", foreign_keys=[raw_material_product_id])
    
    __table_args__ = (
        Index('ix_consumption_order_material', 'production_order_id', 'raw_material_product_id'),
    )


class FinishedGoodsBatch(BaseModel):
    """
    Finished Goods Batches - Output of Production
    Must pass QC before becoming available for dispatch
    """
    __tablename__ = "finished_goods_batches"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), unique=True, nullable=False, index=True)
    quantity_produced = Column(Numeric(15, 3), nullable=False)
    production_order_id = Column(UUID(as_uuid=True), ForeignKey("production_orders.id"), nullable=False)
    expiry_date = Column(Date, nullable=True, index=True)
    qc_status = Column(SQLEnum(QCStatus), default=QCStatus.PENDING, nullable=False, index=True)
    qc_completed_at = Column(DateTime, nullable=True)
    storage_location = Column(String(100), nullable=True)
    
    # Relationships
    product = relationship("Product")
    production_order = relationship("ProductionOrder", back_populates="finished_goods")
    
    __table_args__ = (
        CheckConstraint('quantity_produced > 0', name='positive_quantity_produced'),
        Index('ix_fg_product_qc', 'product_id', 'qc_status'),
    )
    
    def is_available_for_dispatch(self):
        """Check if batch can be dispatched"""
        return self.qc_status == QCStatus.PASS and not self.is_deleted
