"""
Inventory API Serializers
"""

from rest_framework import serializers
from django.utils import timezone
from .models import RawMaterialReceipt, InventoryStock, StockStatus
from products.models import Product, ProductType
from products.serializers import ProductListSerializer


class RawMaterialReceiptSerializer(serializers.ModelSerializer):
    """
    Raw Material Receipt serializer with validation
    """
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_details = ProductListSerializer(source='product', read_only=True)
    days_until_expiry = serializers.SerializerMethodField()
    
    class Meta:
        model = RawMaterialReceipt
        fields = [
            'id', 'supplier_name', 'product', 'product_name', 'product_details',
            'batch_number', 'expiry_date', 'quantity_received',
            'unit_of_measure', 'storage_location', 'received_date',
            'reference_document', 'days_until_expiry',
            'created_at', 'created_by'
        ]
        read_only_fields = ['id', 'unit_of_measure', 'created_at', 'created_by']
    
    def get_days_until_expiry(self, obj):
        """Calculate days until expiry"""
        delta = obj.expiry_date - timezone.now().date()
        return delta.days
    
    def validate_product(self, value):
        """Ensure product is a raw material"""
        if value.product_type != ProductType.RAW_MATERIAL:
            raise serializers.ValidationError(
                "Only raw material products can be received"
            )
        if not value.is_active:
            raise serializers.ValidationError(
                "Cannot receive inactive product"
            )
        return value
    
    def validate_expiry_date(self, value):
        """Ensure expiry date is in future"""
        if value <= timezone.now().date():
            raise serializers.ValidationError(
                "Expiry date must be in the future"
            )
        return value
    
    def validate_quantity_received(self, value):
        """Ensure positive quantity"""
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero"
            )
        return value
    
    def validate_batch_number(self, value):
        """Validate batch number format"""
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError(
                "Batch number must be at least 3 characters"
            )
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Check batch uniqueness for product
        if 'product' in data and 'batch_number' in data:
            product = data['product']
            batch = data['batch_number']
            
            # Check if batch already exists for this product
            existing = RawMaterialReceipt.objects.filter(
                product=product,
                batch_number=batch,
                is_deleted=False
            )
            
            # If updating, exclude current instance
            if self.instance:
                existing = existing.exclude(id=self.instance.id)
            
            if existing.exists():
                raise serializers.ValidationError({
                    'batch_number': f"Batch '{batch}' already exists for product '{product.name}'"
                })
        
        return data


class InventoryStockSerializer(serializers.ModelSerializer):
    """
    Inventory Stock serializer with computed fields
    """
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_details = ProductListSerializer(source='product', read_only=True)
    total_quantity = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = InventoryStock
        fields = [
            'id', 'product', 'product_name', 'product_details',
            'batch_number', 'expiry_date', 'available_quantity',
            'reserved_quantity', 'total_quantity', 'storage_location',
            'status', 'status_display', 'is_expired', 'days_until_expiry',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_total_quantity(self, obj):
        """Calculate total quantity"""
        return float(obj.get_total_quantity())
    
    def get_days_until_expiry(self, obj):
        """Calculate days until expiry"""
        return obj.days_until_expiry()
    
    def get_is_expired(self, obj):
        """Check if expired"""
        return obj.is_expired()


class StockMovementSerializer(serializers.Serializer):
    """
    Serializer for stock movement operations
    (reserve, consume, release)
    """
    quantity = serializers.DecimalField(max_digits=12, decimal_places=3, min_value=0.001)
    remarks = serializers.CharField(required=False, allow_blank=True)
    
    def validate_quantity(self, value):
        """Ensure positive quantity"""
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero")
        return value
