"""
Django Admin configuration for Production
"""
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import ProductionOrder, ProductionConsumption, FinishedGoodsBatch


class ProductionConsumptionInline(admin.TabularInline):
    """Inline for raw material consumptions"""
    model = ProductionConsumption
    extra = 1
    fields = ['raw_material_product', 'planned_quantity', 'actual_quantity', 'wastage_quantity']
    readonly_fields = ['actual_quantity', 'wastage_quantity']


@admin.register(ProductionOrder)
class ProductionOrderAdmin(SimpleHistoryAdmin):
    """Production Order admin"""
    list_display = [
        'order_number', 'product', 'planned_quantity', 'actual_quantity',
        'production_date', 'status', 'created_at'
    ]
    list_filter = ['status', 'production_date', 'product']
    search_fields = ['order_number', 'product__name', 'remarks']
    readonly_fields = [
        'id', 'order_number', 'started_at', 'completed_at',
        'created_at', 'updated_at', 'created_by'
    ]
    inlines = [ProductionConsumptionInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'product', 'production_date')
        }),
        ('Quantities', {
            'fields': ('planned_quantity', 'actual_quantity')
        }),
        ('Status', {
            'fields': ('status', 'started_at', 'completed_at')
        }),
        ('Remarks', {
            'fields': ('remarks',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductionConsumption)
class ProductionConsumptionAdmin(SimpleHistoryAdmin):
    """Production Consumption admin"""
    list_display = [
        'production_order', 'raw_material_product', 'planned_quantity',
        'actual_quantity', 'wastage_quantity'
    ]
    list_filter = ['production_order__status', 'raw_material_product']
    search_fields = ['production_order__order_number', 'raw_material_product__name']


@admin.register(FinishedGoodsBatch)
class FinishedGoodsBatchAdmin(SimpleHistoryAdmin):
    """Finished Goods Batch admin"""
    list_display = [
        'batch_number', 'product', 'quantity_produced', 'available_quantity',
        'expiry_date', 'qc_status', 'created_at'
    ]
    list_filter = ['qc_status', 'expiry_date', 'product']
    search_fields = ['batch_number', 'product__name']
    readonly_fields = [
        'id', 'batch_number', 'expiry_date', 'available_quantity',
        'qc_completed_at', 'created_at', 'updated_at', 'created_by'
    ]
    
    fieldsets = (
        ('Batch Information', {
            'fields': ('batch_number', 'product', 'production_order')
        }),
        ('Quantities & Expiry', {
            'fields': ('quantity_produced', 'available_quantity', 'expiry_date')
        }),
        ('Quality Control', {
            'fields': ('qc_status', 'qc_completed_at')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )
