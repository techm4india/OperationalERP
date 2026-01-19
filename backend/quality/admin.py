"""
Django Admin configuration for Quality
"""
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import QualityCheck


@admin.register(QualityCheck)
class QualityCheckAdmin(SimpleHistoryAdmin):
    """Quality Check admin - read-only for data integrity"""
    list_display = [
        'batch_number', 'product', 'qc_result', 'checked_by', 'checked_at'
    ]
    list_filter = ['qc_result', 'checked_at', 'product']
    search_fields = ['batch_number', 'product__name', 'remarks']
    readonly_fields = [
        'id', 'finished_goods_batch', 'product', 'batch_number',
        'qc_result', 'remarks', 'checked_by', 'checked_at',
        'visual_inspection', 'weight_check', 'packaging_check',
        'created_at', 'updated_at'
    ]
    
    def has_add_permission(self, request):
        """QC should be created through API only"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """QC records are immutable"""
        return False
