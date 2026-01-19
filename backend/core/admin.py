"""
Django Admin configuration for Core models
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Extended User admin with ERP-specific fields"""
    list_display = ['username', 'email', 'role', 'employee_id', 'is_active', 'is_staff']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'employee_id', 'first_name', 'last_name']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('ERP Information', {
            'fields': ('role', 'employee_id', 'phone')
        }),
    )


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read-only audit log viewer"""
    list_display = ['timestamp', 'user', 'action', 'model_name', 'object_id']
    list_filter = ['action', 'model_name', 'timestamp']
    search_fields = ['user__username', 'model_name', 'action']
    readonly_fields = ['user', 'action', 'model_name', 'object_id', 
                      'old_values', 'new_values', 'ip_address', 'timestamp', 'remarks']
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
