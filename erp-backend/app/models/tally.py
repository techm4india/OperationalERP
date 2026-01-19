"""
Tally Models - Finance Integration
Async queue for Tally sync with retry mechanism
"""
from sqlalchemy import Column, String, Text, Integer, DateTime, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import enum

from app.models.base import BaseModel


class TallyEventType(str, enum.Enum):
    """Tally sync event types"""
    PURCHASE = "PURCHASE"
    SALES = "SALES"
    STOCK_JOURNAL = "STOCK_JOURNAL"


class TallySyncStatus(str, enum.Enum):
    """Tally sync status"""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class TallySyncQueue(BaseModel):
    """
    Tally Sync Queue - Async Integration
    
    CRITICAL Design:
    - ERP never waits for Tally response
    - Operations continue even if Tally is down
    - Automatic retry with exponential backoff
    - Manual retry available for admins
    - Idempotent operations
    """
    __tablename__ = "tally_sync_queue"
    
    event_type = Column(SQLEnum(TallyEventType), nullable=False, index=True)
    erp_reference_id = Column(UUID(as_uuid=True), nullable=False, index=True)  # Receipt, Dispatch, etc.
    erp_reference_type = Column(String(50), nullable=False)  # RawMaterialReceipt, DispatchOrder
    payload = Column(Text, nullable=False)  # JSON/XML payload for Tally
    status = Column(SQLEnum(TallySyncStatus), default=TallySyncStatus.PENDING, nullable=False, index=True)
    retry_count = Column(Integer, default=0, nullable=False)
    last_retry_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    synced_at = Column(DateTime, nullable=True)
    tally_voucher_number = Column(String(100), nullable=True)  # Returned by Tally
    
    __table_args__ = (
        Index('ix_tally_status_created', 'status', 'created_at'),
        Index('ix_tally_reference', 'erp_reference_type', 'erp_reference_id'),
    )
    
    def mark_success(self, tally_voucher_number: str = None):
        """Mark sync as successful"""
        self.status = TallySyncStatus.SUCCESS
        self.synced_at = datetime.utcnow()
        if tally_voucher_number:
            self.tally_voucher_number = tally_voucher_number
    
    def mark_failed(self, error_message: str):
        """Mark sync as failed"""
        self.status = TallySyncStatus.FAILED
        self.error_message = error_message
        self.retry_count += 1
        self.last_retry_at = datetime.utcnow()
    
    def can_retry(self, max_retries: int = 3):
        """Check if sync can be retried"""
        return self.retry_count < max_retries and self.status == TallySyncStatus.FAILED
