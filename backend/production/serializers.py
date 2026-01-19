"""
Production API Serializers
"""

from rest_framework import serializers
from django.db import transaction
from .models import (
    ProductionOrder, ProductionConsumption, FinishedGoodsBatch,
    ProductionStatus, QCStatus
)
from products.models import Product, ProductType
from products.serializers import ProductListSerializer


class ProductionConsumptionSerializer(serializers.ModelSerializer):
    """Production consumption (BOM line) serializer"""
    raw_material_name = serializers.CharField(source='raw_material_product.name', read_only=True)
    raw_material_details = ProductListSerializer(source='raw_material_product', read_only=True)
    unit_of_measure = serializers.CharField(source='raw_material_product.unit_of_measure', read_only=True)
    
    class Meta:
        model = ProductionConsumption
        fields = [
            'id', 'raw_material_product', 'raw_material_name', 'raw_material_details',
            'batch_number', 'planned_quantity', 'actual_quantity', 'wastage_quantity',
            'unit_of_measure', 'created_at'
        ]
        read_only_fields = ['id', 'actual_quantity', 'wastage_quantity', 'created_at']
    
    def validate_raw_material_product(self, value):
        """Ensure product is a raw material"""
        if value.product_type != ProductType.RAW_MATERIAL:
            raise serializers.ValidationError("Must be a raw material")
        if not value.is_active:
            raise serializers.ValidationError("Cannot use inactive product")
        return value


class ProductionOrderSerializer(serializers.ModelSerializer):
    """Production order serializer with nested consumptions"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_details = ProductListSerializer(source='product', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    raw_material_consumptions = ProductionConsumptionSerializer(many=True, required=False)
    can_start_info = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductionOrder
        fields = [
            'id', 'order_number', 'product', 'product_name', 'product_details',
            'planned_quantity', 'actual_quantity', 'production_date',
            'status', 'status_display', 'started_at', 'completed_at',
            'remarks', 'raw_material_consumptions', 'can_start_info',
            'created_at', 'created_by'
        ]
        read_only_fields = [
            'id', 'order_number', 'actual_quantity', 'started_at',
            'completed_at', 'created_at', 'created_by'
        ]
    
    def get_can_start_info(self, obj):
        """Check if production can start"""
        can_start, reason = obj.can_start()
        return {
            'can_start': can_start,
            'reason': reason
        }
    
    def validate_product(self, value):
        """Ensure product is a finished good"""
        if value.product_type != ProductType.FINISHED_GOOD:
            raise serializers.ValidationError("Can only produce finished goods")
        if not value.is_active:
            raise serializers.ValidationError("Cannot produce inactive product")
        return value
    
    def validate_planned_quantity(self, value):
        """Validate planned quantity"""
        if value <= 0:
            raise serializers.ValidationError("Planned quantity must be greater than zero")
        return value
    
    @transaction.atomic
    def create(self, validated_data):
        """Create production order with consumptions"""
        consumptions_data = validated_data.pop('raw_material_consumptions', [])
        
        # Create production order
        production_order = ProductionOrder.objects.create(**validated_data)
        
        # Create consumptions
        for consumption_data in consumptions_data:
            ProductionConsumption.objects.create(
                production_order=production_order,
                **consumption_data
            )
        
        return production_order


class ProductionOrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = ProductionOrder
        fields = [
            'id', 'order_number', 'product_name', 'planned_quantity',
            'actual_quantity', 'production_date', 'status', 'status_display'
        ]


class FinishedGoodsBatchSerializer(serializers.ModelSerializer):
    """Finished goods batch serializer"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_details = ProductListSerializer(source='product', read_only=True)
    production_order_number = serializers.CharField(source='production_order.order_number', read_only=True)
    qc_status_display = serializers.CharField(source='get_qc_status_display', read_only=True)
    days_until_expiry = serializers.SerializerMethodField()
    traceability = serializers.SerializerMethodField()
    
    class Meta:
        model = FinishedGoodsBatch
        fields = [
            'id', 'product', 'product_name', 'product_details',
            'batch_number', 'expiry_date', 'quantity_produced',
            'available_quantity', 'production_order', 'production_order_number',
            'qc_status', 'qc_status_display', 'qc_completed_at',
            'days_until_expiry', 'traceability', 'created_at'
        ]
        read_only_fields = [
            'id', 'batch_number', 'expiry_date', 'available_quantity',
            'qc_completed_at', 'created_at'
        ]
    
    def get_days_until_expiry(self, obj):
        """Calculate days until expiry"""
        from django.utils import timezone
        delta = obj.expiry_date - timezone.now().date()
        return delta.days
    
    def get_traceability(self, obj):
        """Get traceability information"""
        return obj.get_traceability_info()


class StartProductionSerializer(serializers.Serializer):
    """Serializer for starting production"""
    remarks = serializers.CharField(required=False, allow_blank=True)


class CompleteProductionSerializer(serializers.Serializer):
    """Serializer for completing production"""
    actual_quantity = serializers.DecimalField(max_digits=12, decimal_places=3, min_value=0.001)
    remarks = serializers.CharField(required=False, allow_blank=True)
    
    def validate_actual_quantity(self, value):
        """Ensure positive quantity"""
        if value <= 0:
            raise serializers.ValidationError("Actual quantity must be greater than zero")
        return value


class CancelProductionSerializer(serializers.Serializer):
    """Serializer for cancelling production"""
    reason = serializers.CharField(required=True)
