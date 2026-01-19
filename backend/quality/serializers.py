"""
Quality API Serializers
"""

from rest_framework import serializers
from .models import QualityCheck, QCResult
from products.serializers import ProductListSerializer


class QualityCheckSerializer(serializers.ModelSerializer):
    """Quality Check serializer"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_details = ProductListSerializer(source='product', read_only=True)
    checked_by_name = serializers.CharField(source='checked_by.get_full_name', read_only=True)
    qc_result_display = serializers.CharField(source='get_qc_result_display', read_only=True)
    
    class Meta:
        model = QualityCheck
        fields = [
            'id', 'finished_goods_batch', 'product', 'product_name', 'product_details',
            'batch_number', 'qc_result', 'qc_result_display', 'remarks',
            'checked_by', 'checked_by_name', 'checked_at',
            'visual_inspection', 'weight_check', 'packaging_check'
        ]
        read_only_fields = ['id', 'product', 'batch_number', 'checked_by', 'checked_at']
    
    def validate_finished_goods_batch(self, value):
        """Ensure batch is pending QC"""
        from production.models import QCStatus
        
        if value.qc_status != QCStatus.PENDING:
            raise serializers.ValidationError(
                f"QC already completed for this batch. Status: {value.get_qc_status_display()}"
            )
        return value
    
    def validate(self, data):
        """Ensure user can perform QC"""
        user = self.context['request'].user
        
        if not user.can_perform_qc():
            raise serializers.ValidationError(
                "Only QC users can perform quality checks"
            )
        
        return data
    
    def create(self, validated_data):
        """Set checked_by from request user"""
        validated_data['checked_by'] = self.context['request'].user
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        """Prevent updates"""
        raise serializers.ValidationError("Quality check records cannot be modified")


class QualityCheckCreateSerializer(serializers.Serializer):
    """Simplified serializer for creating QC records"""
    finished_goods_batch_id = serializers.UUIDField()
    qc_result = serializers.ChoiceField(choices=QCResult.choices)
    remarks = serializers.CharField()
    visual_inspection = serializers.BooleanField(default=False)
    weight_check = serializers.BooleanField(default=False)
    packaging_check = serializers.BooleanField(default=False)
