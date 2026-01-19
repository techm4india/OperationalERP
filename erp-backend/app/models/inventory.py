"""
Inventory Models - Stock Management
Raw material receipts, batch stock, movement ledger
"""
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum as SQLEnum, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timedelta
import enum

from app.models.base import BaseModel


class StockStatus(str, enum.Enum):
    """Inventory stock status"""
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    DISPATCHED = "DISPATCHED"
    EXPIRED = "EXPIRED"
    BLOCKED = "BLOCKED"


class MovementType(str, enum.Enum):
    """Stock movement types for audit trail"""
    RECEIPT = "RECEIPT"
    PRODUCTION_CONSUMPTION = "PRODUCTION_CONSUMPTION"
    PRODUCTION_OUTPUT = "PRODUCTION_OUTPUT"
    DISPATCH = "DISPATCH"
    ADJUSTMENT = "ADJUSTMENT"


class RawMaterialReceipt(BaseModel):
    """
    Raw Material Receipts - Incoming shipments
    Similar to Odoo incoming shipments
    """
    __tablename__ = "raw_material_receipts"
    
    receipt_number = Column(String(50), unique=True, nullable=False, index=True)
    supplier_name = Column(String(200), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    quantity_received = Column(Numeric(15, 3), nullable=False)
    expiry_date = Column(Date, nullable=True)
    received_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    storage_location = Column(String(100), nullable=True)
    reference_document = Column(String(100), nullable=True)
    
    # Relationships
    product = relationship("Product", backref="receipts")
    
    __table_args__ = (
        CheckConstraint('quantity_received > 0', name='positive_quantity'),
        Index('ix_receipt_product_batch', 'product_id', 'batch_number'),
    )


class InventoryStock(BaseModel):
    """
    Real-time Inventory Stock - Batch-wise
    Similar to Odoo stock.quant + stock.lot
    
    CRITICAL: This is the single source of truth for stock levels
    All stock movements must update this table in a transaction
    """
    __tablename__ = "inventory_stock"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    available_quantity = Column(Numeric(15, 3), nullable=False, default=0)
    reserved_quantity = Column(Numeric(15, 3), nullable=False, default=0)
    expiry_date = Column(Date, nullable=True, index=True)
    storage_location = Column(String(100), nullable=True)
    status = Column(SQLEnum(StockStatus), default=StockStatus.AVAILABLE, nullable=False, index=True)
    
    # Relationships
    product = relationship("Product", backref="stock")
    
    __table_args__ = (
        CheckConstraint('available_quantity >= 0', name='no_negative_available'),
        CheckConstraint('reserved_quantity >= 0', name='no_negative_reserved'),
        Index('ix_stock_product_batch', 'product_id', 'batch_number', unique=True),
        Index('ix_stock_expiry_status', 'expiry_date', 'status'),
    )
    
    def is_expired(self):
        """Check if batch is expired"""
        if self.expiry_date:
            return datetime.now().date() > self.expiry_date
        return False
    
    def days_to_expiry(self):
        """Calculate days until expiry"""
        if self.expiry_date:
            return (self.expiry_date - datetime.now().date()).days
        return None
    
    def is_expiring_soon(self, days=30):
        """Check if batch is expiring within specified days"""
        days_left = self.days_to_expiry()
        return days_left is not None and 0 < days_left <= days


class StockMovementLedger(BaseModel):
    """
    Stock Movement Ledger - IMMUTABLE Audit Trail
    Every stock change is logged here
    
    CRITICAL: This table is NEVER updated or deleted
    Provides complete traceability for audits
    """
    __tablename__ = "stock_movement_ledger"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(100), nullable=False, index=True)
    movement_type = Column(SQLEnum(MovementType), nullable=False, index=True)
    quantity = Column(Numeric(15, 3), nullable=False)  # Positive for IN, Negative for OUT
    reference_type = Column(String(50), nullable=True)  # ProductionOrder, DispatchOrder, etc.
    reference_id = Column(UUID(as_uuid=True), nullable=True)
    remarks = Column(String(500), nullable=True)
    movement_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    performed_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Relationships
    product = relationship("Product")
    performed_by = relationship("User")
    
    __table_args__ = (
        Index('ix_ledger_product_batch_date', 'product_id', 'batch_number', 'movement_date'),
        Index('ix_ledger_reference', 'reference_type', 'reference_id'),
    )
