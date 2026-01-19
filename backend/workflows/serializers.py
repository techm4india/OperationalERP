"""
Workflow API Serializers
"""

from rest_framework import serializers
from django.db import transaction
from .models import (
    BOMTemplate, BOMLine, DispatchOrder, DispatchLine,
    TallySyncQueue, StockMovementLedger, DispatchStatus, TallySyncStatus
)
from products.models import Product
from products.serializers import ProductListSerializer
from production.models import FinishedGoodsBatch
from production.serializers import FinishedGoodsBatchSerializer


class BOMLineSerializer(serializers.ModelSerializer):
    """BOM Line serializer"""
    raw_material_name = serializers.CharField(source='raw_material.name', read_only=True)
    raw_material_unit = serializers.CharField(source='raw_material.unit_of_measure', read_only=True)
    required_quantity = serializers.SerializerMethodField()
    
    class Meta:
        model = BOMLine
        fields = [
            'id', 'raw_material', 'raw_material_name', 'raw_material_unit',
            'quantity_per_unit', 'wastage_percentage', 'is_optional',
            'required_quantity', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_required_quantity(self, obj):
        """Calculate required quantity for context-provided output quantity"""
        output_quantity = self.context.get('output_quantity', 1)
        return float(obj.calculate_required_quantity(output_quantity))


class BOMTemplateSerializer(serializers.ModelSerializer):
    """BOM Template serializer with nested lines"""
    finished_product_name = serializers.CharField(source='finished_product.name', read_only=True)
    finished_product_details = ProductListSerializer(source='finished_product', read_only=True)
    bom_lines = BOMLineSerializer(many=True, read_only=True)
    total_input_quantity = serializers.SerializerMethodField()
    
    class Meta:
        model = BOMTemplate
        fields = [
            'id', 'finished_product', 'finished_product_name', 'finished_product_details',
            'name', 'version', 'is_active', 'expected_yield_percentage',
            'notes', 'bom_lines', 'total_input_quantity', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_total_input_quantity(self, obj):
        """Calculate total input needed for context-provided output"""
        output_quantity = self.context.get('output_quantity', 100)
        return float(obj.get_total_input_quantity(output_quantity))


class DispatchLineSerializer(serializers.ModelSerializer):
    """Dispatch line serializer"""
    product_name = serializers.CharField(source='finished_batch.product.name', read_only=True)
    batch_number = serializers.CharField(source='finished_batch.batch_number', read_only=True)
    expiry_date = serializers.DateField(source='finished_batch.expiry_date', read_only=True)
    days_to_expiry = serializers.SerializerMethodField()
    batch_details = FinishedGoodsBatchSerializer(source='finished_batch', read_only=True)
    
    class Meta:
        model = DispatchLine
        fields = [
            'id', 'finished_batch', 'product_name', 'batch_number',
            'batch_details', 'expiry_date', 'days_to_expiry',
            'quantity_dispatched', 'rate', 'storage_location',
            'reserved_quantity', 'created_at'
        ]
        read_only_fields = ['id', 'reserved_quantity', 'created_at']
    
    def get_days_to_expiry(self, obj):
        """Calculate days to expiry"""
        from django.utils import timezone
        delta = obj.finished_batch.expiry_date - timezone.now().date()
        return delta.days


class DispatchOrderSerializer(serializers.ModelSerializer):
    """Dispatch order serializer with nested lines"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    dispatch_lines = DispatchLineSerializer(many=True, read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    total_items = serializers.SerializerMethodField()
    can_approve = serializers.SerializerMethodField()
    can_dispatch = serializers.SerializerMethodField()
    
    class Meta:
        model = DispatchOrder
        fields = [
            'id', 'dispatch_number', 'customer_name', 'customer_address',
            'dispatch_date', 'status', 'status_display',
            'vehicle_number', 'driver_name', 'driver_phone',
            'remarks', 'approved_by', 'approved_by_name', 'approved_at',
            'dispatched_at', 'dispatch_lines', 'total_items',
            'can_approve', 'can_dispatch', 'created_at', 'created_by'
        ]
        read_only_fields = [
            'id', 'dispatch_number', 'approved_by', 'approved_at',
            'dispatched_at', 'created_at', 'created_by'
        ]
    
    def get_total_items(self, obj):
        """Count total line items"""
        return obj.dispatch_lines.filter(is_deleted=False).count()
    
    def get_can_approve(self, obj):
        """Check if can be approved"""
        return obj.status == DispatchStatus.DRAFT
    
    def get_can_dispatch(self, obj):
        """Check if can be dispatched"""
        return obj.status in [DispatchStatus.RESERVED, DispatchStatus.PACKED]


class DispatchOrderCreateSerializer(serializers.Serializer):
    """Simplified serializer for creating dispatch orders"""
    customer_name = serializers.CharField(max_length=200)
    customer_address = serializers.CharField()
    dispatch_date = serializers.DateField()
    vehicle_number = serializers.CharField(max_length=50, required=False, allow_blank=True)
    driver_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    driver_phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    remarks = serializers.CharField(required=False, allow_blank=True)
    
    items = serializers.ListField(
        child=serializers.DictField(),
        help_text="List of items to dispatch"
    )


class TallySyncQueueSerializer(serializers.ModelSerializer):
    """Tally sync queue serializer"""
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    can_retry = serializers.SerializerMethodField()
    
    class Meta:
        model = TallySyncQueue
        fields = [
            'id', 'event_type', 'event_type_display', 'erp_reference_id',
            'reference_number', 'payload', 'xml_payload',
            'status', 'status_display', 'retry_count', 'max_retries',
            'error_message', 'tally_voucher_number', 'synced_at',
            'can_retry', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'xml_payload', 'retry_count', 'tally_voucher_number',
            'synced_at', 'created_at', 'updated_at'
        ]
    
    def get_can_retry(self, obj):
        """Check if can be retried"""
        return obj.status == TallySyncStatus.FAILED and obj.retry_count < obj.max_retries


class StockMovementLedgerSerializer(serializers.ModelSerializer):
    """Stock movement ledger serializer (read-only)"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    movement_type_display = serializers.CharField(source='get_movement_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = StockMovementLedger
        fields = [
            'id', 'product', 'product_name', 'batch_number',
            'movement_type', 'movement_type_display', 'quantity',
            'reference_type', 'reference_id', 'reference_number',
            'remarks', 'created_by', 'created_by_name', 'created_at'
        ]
        read_only_fields = '__all__'


class FEFOSuggestionSerializer(serializers.Serializer):
    """Serializer for FEFO dispatch suggestions"""
    product_id = serializers.UUIDField()
    required_quantity = serializers.DecimalField(max_digits=12, decimal_places=3)


class BatchTraceabilitySerializer(serializers.Serializer):
    """Serializer for batch traceability report"""
    batch_number = serializers.CharField()
