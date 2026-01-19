"""
Dispatch Models - Sales Orders & Shipments
Dispatch orders with FEFO batch selection
"""
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum as SQLEnum, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import enum

from app.models.base import BaseModel


class DispatchStatus(str, enum.Enum):
    """Dispatch order status"""
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    DISPATCHED = "DISPATCHED"
    CANCELLED = "CANCELLED"


class DispatchOrder(BaseModel):
    """
    Dispatch Orders - Customer Shipments
    Reduces inventory and triggers Tally sales event
    """
    __tablename__ = "dispatch_orders"
    
    dispatch_number = Column(String(50), unique=True, nullable=False, index=True)
    customer_name = Column(String(200), nullable=False, index=True)
    dispatch_date = Column(Date, nullable=False, index=True)
    status = Column(SQLEnum(DispatchStatus), default=DispatchStatus.DRAFT, nullable=False, index=True)
    approved_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    dispatched_at = Column(DateTime, nullable=True)
    vehicle_number = Column(String(50), nullable=True)
    remarks = Column(String(500), nullable=True)
    
    # Relationships
    approved_by = relationship("User")
    lines = relationship("DispatchLine", back_populates="dispatch_order", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('ix_dispatch_date_status', 'dispatch_date', 'status'),
    )


class DispatchLine(BaseModel):
    """
    Dispatch Order Lines - Individual items
    Links to specific finished goods batches (FEFO)
    """
    __tablename__ = "dispatch_lines"
    
    dispatch_order_id = Column(UUID(as_uuid=True), ForeignKey("dispatch_orders.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    quantity = Column(Numeric(15, 3), nullable=False)
    unit_price = Column(Numeric(15, 2), nullable=True)  # Optional, for reference only
    
    # Relationships
    dispatch_order = relationship("DispatchOrder", back_populates="lines")
    product = relationship("Product")
    
    __table_args__ = (
        CheckConstraint('quantity > 0', name='positive_dispatch_quantity'),
        Index('ix_dispatch_line_product_batch', 'dispatch_order_id', 'product_id', 'batch_number'),
    )
