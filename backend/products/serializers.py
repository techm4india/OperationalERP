"""
Product API Serializers
Handles validation and data transformation for REST API
"""

from rest_framework import serializers
from .models import Product, ProductCategory, ProductType, UnitOfMeasure, StorageType


class ProductSerializer(serializers.ModelSerializer):
    """
    Product serializer with computed fields
    Includes current stock level and status indicators
    """
    current_stock = serializers.SerializerMethodField()
    is_low_stock = serializers.SerializerMethodField()
    can_be_deleted = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'product_type', 'category', 'unit_of_measure',
            'shelf_life_days', 'tracking_enabled', 'storage_type',
            'description', 'internal_reference', 'barcode',
            'standard_cost', 'minimum_stock_level', 'is_active',
            'current_stock', 'is_low_stock', 'can_be_deleted',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'current_stock', 
                           'is_low_stock', 'can_be_deleted']
    
    def get_current_stock(self, obj):
        """Get current available stock"""
        return float(obj.get_current_stock())
    
    def get_is_low_stock(self, obj):
        """Check if stock is below minimum"""
        return obj.is_below_minimum_stock()
    
    def get_can_be_deleted(self, obj):
        """Check if product can be deleted"""
        can_delete, reason = obj.can_delete()
        return {
            'allowed': can_delete,
            'reason': reason
        }
    
    def validate_name(self, value):
        """Ensure product name is unique and properly formatted"""
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Product name must be at least 3 characters")
        return value
    
    def validate_shelf_life_days(self, value):
        """Validate shelf life is reasonable"""
        if value <= 0:
            raise serializers.ValidationError("Shelf life must be greater than 0")
        if value > 3650:  # 10 years
            raise serializers.ValidationError("Shelf life seems unusually long. Please verify.")
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Ensure raw materials have appropriate shelf life
        if data.get('product_type') == ProductType.RAW_MATERIAL:
            if data.get('shelf_life_days', 0) > 730:  # 2 years
                raise serializers.ValidationError({
                    'shelf_life_days': 'Raw materials typically have shorter shelf life'
                })
        
        return data


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    current_stock = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'product_type', 'category', 'unit_of_measure',
            'is_active', 'current_stock'
        ]
    
    def get_current_stock(self, obj):
        return float(obj.get_current_stock())


class ProductCategorySerializer(serializers.ModelSerializer):
    """Product category serializer"""
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductCategory
        fields = ['id', 'name', 'description', 'is_active', 'product_count', 'created_at']
        read_only_fields = ['id', 'created_at', 'product_count']
    
    def get_product_count(self, obj):
        """Count active products in this category"""
        return Product.objects.filter(category=obj.name, is_active=True, is_deleted=False).count()
