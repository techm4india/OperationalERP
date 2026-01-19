"""
CORE MODELS - Base classes and User management
Similar to Odoo's res.users and access control
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
import uuid


class UserRole(models.TextChoices):
    """
    Role-based access control for ERP operations
    Each role has specific permissions enforced at model and API level
    """
    STORE_USER = 'STORE_USER', 'Store User'
    PRODUCTION_USER = 'PRODUCTION_USER', 'Production User'
    QC_USER = 'QC_USER', 'QC User'
    MANAGER = 'MANAGER', 'Manager'
    ADMIN = 'ADMIN', 'Admin'


class User(AbstractUser):
    """
    Extended User model with ERP-specific roles
    Replaces Django's default User model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.CharField(max_length=100, blank=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.STORE_USER,
        help_text="User's operational role in the ERP system"
    )
    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    
    # Fix reverse accessor clashes
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='erp_users',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='erp_users',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )
    
    class Meta:
        db_table = 'erp_users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def has_role(self, *roles):
        """Check if user has any of the specified roles"""
        return self.role in roles
    
    def can_modify_inventory(self):
        """Store users and admins can modify inventory"""
        return self.role in [UserRole.STORE_USER, UserRole.ADMIN]
    
    def can_modify_production(self):
        """Production users and admins can modify production"""
        return self.role in [UserRole.PRODUCTION_USER, UserRole.ADMIN]
    
    def can_perform_qc(self):
        """Only QC users and admins can perform quality checks"""
        return self.role in [UserRole.QC_USER, UserRole.ADMIN]
    
    def is_read_only(self):
        """Managers are read-only"""
        return self.role == UserRole.MANAGER


class BaseModel(models.Model):
    """
    Abstract base model with common fields for audit trail
    All ERP models inherit from this for consistency
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='%(class)s_created',
        null=True,
        blank=True
    )
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
    
    def soft_delete(self, user=None):
        """
        Soft delete implementation - no hard deletes in ERP
        Preserves referential integrity and audit trail
        """
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        if user:
            self.deleted_by = user
        self.save()


class AuditLog(models.Model):
    """
    Comprehensive audit log for all critical operations
    Tracks who did what, when, and why
    Similar to Odoo's mail.message for tracking
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    action = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    object_id = models.UUIDField()
    old_values = models.JSONField(null=True, blank=True)
    new_values = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    remarks = models.TextField(blank=True)
    
    class Meta:
        db_table = 'erp_audit_log'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['model_name', 'object_id']),
            models.Index(fields=['user', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.model_name} at {self.timestamp}"


def log_audit(user, action, instance, old_values=None, new_values=None, remarks=''):
    """
    Helper function to create audit log entries
    Called from signals and critical business operations
    """
    AuditLog.objects.create(
        user=user,
        action=action,
        model_name=instance.__class__.__name__,
        object_id=instance.id,
        old_values=old_values,
        new_values=new_values,
        remarks=remarks
    )
