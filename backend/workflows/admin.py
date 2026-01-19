"""
Django Admin configuration for Workflows
"""
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import (
    BOMTemplate, BOMLine, DispatchOrder, DispatchLine,
    TallySyncQueue, StockMovementLedger
)


class BOMLineInline(admin.TabularInline):
    """Inline for BOM lines"""
    model = BOMLine
    extra = 1
    fields = ['raw_material', 'quantity_per_unit', 'wastage_percentage', 'is_optional']


@admin.register(BOMTemplate)
class BOMTemplateAdmin(SimpleHistoryAdmin):
    """BOM Template admin"""
    list_display = [
        'name', 'finished_product', 'version', 'expected_yield_percentage',
        'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'finished_product']
    search_fields = ['name', 'version']
    inlines = [BOMLineInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('finished_product', 'name', 'version', 'is_active')
        }),
        ('Yield & Wastage', {
            'fields': ('expected_yield_percentage',)
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )


class DispatchLineInline(admin.TabularInline):
    """Inline for dispatch lines"""
    model = DispatchLine
    extra = 0
    fields = ['finished_batch', 'quantity_dispatched', 'rate', 'storage_location']
    readonly_fields = ['reserved_quantity']


@admin.register(DispatchOrder)
class DispatchOrderAdmin(SimpleHistoryAdmin):
    """Dispatch Order admin"""
    list_display = [
        'dispatch_number', 'customer_name', 'dispatch_date',
        'status', 'approved_by', 'dispatched_at'
    ]
    list_filter = ['status', 'dispatch_date', 'customer_name']
    search_fields = ['dispatch_number', 'customer_name', 'vehicle_number']
    readonly_fields = [
        'dispatch_number', 'approved_by', 'approved_at', 'dispatched_at'
    ]
    inlines = [DispatchLineInline]
    
    fieldsets = (
        ('Dispatch Information', {
            'fields': ('dispatch_number', 'customer_name', 'customer_address', 'dispatch_date')
        }),
        ('Transport Details', {
            'fields': ('vehicle_number', 'driver_name', 'driver_phone')
        }),
        ('Status', {
            'fields': ('status', 'approved_by', 'approved_at', 'dispatched_at')
        }),
        ('Remarks', {
            'fields': ('remarks',)
        }),
    )


@admin.register(TallySyncQueue)
class TallySyncQueueAdmin(admin.ModelAdmin):
    """Tally Sync Queue admin"""
    list_display = [
        'reference_number', 'event_type', 'status', 'retry_count',
        'tally_voucher_number', 'created_at'
    ]
    list_filter = ['event_type', 'status', 'created_at']
    search_fields = ['reference_number', 'tally_voucher_number', 'error_message']
    readonly_fields = [
        'event_type', 'erp_reference_id', 'reference_number',
        'payload', 'xml_payload', 'retry_count', 'tally_voucher_number',
        'synced_at', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Sync Information', {
            'fields': ('event_type', 'erp_reference_id', 'reference_number')
        }),
        ('Payload', {
            'fields': ('payload', 'xml_payload'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'retry_count', 'max_retries', 'error_message')
        }),
        ('Result', {
            'fields': ('tally_voucher_number', 'synced_at')
        }),
    )
    
    def has_add_permission(self, request):
        """Tally sync entries created by system"""
        return False


@admin.register(StockMovementLedger)
class StockMovementLedgerAdmin(SimpleHistoryAdmin):
    """Stock Movement Ledger admin (read-only)"""
    list_display = [
        'product', 'batch_number', 'movement_type', 'quantity',
        'reference_number', 'created_at', 'created_by'
    ]
    list_filter = ['movement_type', 'product', 'created_at']
    search_fields = ['batch_number', 'reference_number']
    readonly_fields = [
        'product', 'batch_number', 'movement_type', 'quantity',
        'reference_type', 'reference_id', 'reference_number',
        'remarks', 'created_by', 'created_at'
    ]
    
    def has_add_permission(self, request):
        """Movement ledger is append-only via system"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Movement ledger entries cannot be deleted"""
        return False
