"""
User Model - Authentication & Authorization
Role-based access control for ERP operations
"""
from sqlalchemy import Column, String, Boolean
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


class User(Base):
    """
    User model with role-based access control
    Handles authentication and authorization
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    role = Column(String(20), nullable=False, index=True)  # STORE_USER, PRODUCTION_USER, QC_USER, MANAGER, ADMIN
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    
    def has_role(self, *roles):
        """Check if user has any of the specified roles"""
        return self.role in roles
    
    def can_modify_inventory(self):
        """Store users and admins can modify inventory"""
        from app.core.security import UserRole
        return self.role in [UserRole.STORE_USER, UserRole.ADMIN]
    
    def can_create_production(self):
        """Production users, managers, and admins can create production orders"""
        from app.core.security import UserRole
        return self.role in [UserRole.PRODUCTION_USER, UserRole.MANAGER, UserRole.ADMIN]
    
    def can_perform_qc(self):
        """QC users and admins can perform quality checks"""
        from app.core.security import UserRole
        return self.role in [UserRole.QC_USER, UserRole.ADMIN]
    
    def can_approve_dispatch(self):
        """Managers and admins can approve dispatch"""
        from app.core.security import UserRole
        return self.role in [UserRole.MANAGER, UserRole.ADMIN]
