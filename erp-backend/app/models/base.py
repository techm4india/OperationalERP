"""
Base Model - Common fields for all models
Audit trail, soft delete, timestamps
"""
from sqlalchemy import Column, DateTime, Boolean, String
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.core.database import Base


class BaseModel(Base):
    """
    Abstract base model with common fields
    All ERP models inherit from this
    
    Features:
    - UUID primary key
    - Created/updated timestamps
    - Soft delete support
    - Created by user tracking
    """
    __abstract__ = True
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False, index=True)
    created_by_id = Column(UUID(as_uuid=True), nullable=True)  # FK to User
    
    def soft_delete(self):
        """Soft delete - mark as deleted instead of removing from DB"""
        self.is_deleted = True
        self.updated_at = datetime.utcnow()
    
    def to_dict(self):
        """Convert model to dictionary"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            elif isinstance(value, uuid.UUID):
                value = str(value)
            result[column.name] = value
        return result
