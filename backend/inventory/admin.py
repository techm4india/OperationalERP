"""
Django Admin configuration for Inventory
"""
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import RawMaterialReceipt, InventoryStock


@admin.register(RawMaterialReceipt)
class RawMaterialReceiptAdmin(SimpleHistoryAdmin):
    """Raw Material Receipt admin"""
    list_display = [
        'batch_number', 'product', 'supplier_name', 'quantity_received',
        'received_date', 'expiry_date', 'storage_location'
    ]
    list_filter = ['received_date', 'expiry_date', 'supplier_name', 'product']
    search_fields = ['batch_number', 'supplier_name', 'reference_document']
    readonly_fields = ['id', 'unit_of_measure', 'created_at', 'updated_at', 'created_by']
    
    fieldsets = (
        ('Receipt Information', {
            'fields': ('supplier_name', 'received_date', 'reference_document')
        }),
        ('Product Details', {
            'fields': ('product', 'batch_number', 'quantity_received', 
                      'unit_of_measure', 'expiry_date')
        }),
        ('Storage', {
            'fields': ('storage_location',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )


@admin.register(InventoryStock)
class InventoryStockAdmin(SimpleHistoryAdmin):
    """Inventory Stock admin"""
    list_display = [
        'product', 'batch_number', 'available_quantity', 'reserved_quantity',
        'expiry_date', 'status', 'storage_location'
    ]
    list_filter = ['status', 'expiry_date', 'product', 'storage_location']
    search_fields = ['batch_number', 'product__name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    fieldsets = (
        ('Product & Batch', {
            'fields': ('product', 'batch_number', 'expiry_date')
        }),
        ('Quantities', {
            'fields': ('available_quantity', 'reserved_quantity')
        }),
        ('Storage & Status', {
            'fields': ('storage_location', 'status')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make quantities read-only for safety"""
        if obj:  # Editing existing object
            return self.readonly_fields + ('available_quantity', 'reserved_quantity')
        return self.readonly_fields
