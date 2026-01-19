"""
Django Admin configuration for Products
"""
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Product, ProductCategory


@admin.register(Product)
class ProductAdmin(SimpleHistoryAdmin):
    """Product admin with history tracking"""
    list_display = [
        'name', 'product_type', 'category', 'unit_of_measure',
        'shelf_life_days', 'storage_type', 'is_active', 'created_at'
    ]
    list_filter = ['product_type', 'storage_type', 'is_active', 'category']
    search_fields = ['name', 'internal_reference', 'barcode', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'product_type', 'category', 'description')
        }),
        ('Measurement & Tracking', {
            'fields': ('unit_of_measure', 'shelf_life_days', 'tracking_enabled')
        }),
        ('Storage & Inventory', {
            'fields': ('storage_type', 'minimum_stock_level')
        }),
        ('References', {
            'fields': ('internal_reference', 'barcode', 'standard_cost')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    """Product category admin"""
    list_display = ['name', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['is_active']
