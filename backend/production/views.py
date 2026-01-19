"""
Production API Views
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction

from .models import ProductionOrder, FinishedGoodsBatch, ProductionStatus, QCStatus
from .serializers import (
    ProductionOrderSerializer,
    ProductionOrderListSerializer,
    FinishedGoodsBatchSerializer,
    StartProductionSerializer,
    CompleteProductionSerializer,
    CancelProductionSerializer
)
from core.models import UserRole, log_audit


class ProductionOrderViewSet(viewsets.ModelViewSet):
    """
    Production Order API
    
    Permissions:
    - CREATE/UPDATE: Production users and Admins
    - LIST/RETRIEVE: All authenticated users
    - DELETE: Admin only
    """
    queryset = ProductionOrder.objects.filter(is_deleted=False)
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'status', 'production_date']
    search_fields = ['order_number', 'remarks']
    ordering_fields = ['production_date', 'created_at']
    ordering = ['-production_date']
    
    def get_serializer_class(self):
        """Use lightweight serializer for list view"""
        if self.action == 'list':
            return ProductionOrderListSerializer
        return ProductionOrderSerializer
    
    def perform_create(self, serializer):
        """Create production order"""
        user = self.request.user
        
        if not user.can_modify_production():
            raise PermissionError("You don't have permission to create production orders")
        
        order = serializer.save(created_by=user)
        
        # Audit log
        log_audit(
            user=user,
            action='CREATE_PRODUCTION_ORDER',
            instance=order,
            new_values=serializer.data,
            remarks=f"Production order {order.order_number} created"
        )
    
    def perform_update(self, serializer):
        """Update production order (only in DRAFT status)"""
        user = self.request.user
        
        if not user.can_modify_production():
            raise PermissionError("You don't have permission to update production orders")
        
        instance = serializer.instance
        if instance.status != ProductionStatus.DRAFT:
            raise PermissionError("Can only update orders in DRAFT status")
        
        old_data = ProductionOrderSerializer(instance).data
        order = serializer.save()
        
        # Audit log
        log_audit(
            user=user,
            action='UPDATE_PRODUCTION_ORDER',
            instance=order,
            old_values=old_data,
            new_values=serializer.data,
            remarks=f"Production order {order.order_number} updated"
        )
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start production - reserves materials"""
        order = self.get_object()
        
        if not request.user.can_modify_production():
            return Response(
                {"error": "You don't have permission to start production"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = StartProductionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            with transaction.atomic():
                order.start_production(user=request.user)
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='START_PRODUCTION',
                    instance=order,
                    remarks=f"Production started: {order.order_number}"
                )
            
            return Response({
                'message': 'Production started successfully',
                'order': ProductionOrderSerializer(order).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete production - consumes materials and creates finished goods"""
        order = self.get_object()
        
        if not request.user.can_modify_production():
            return Response(
                {"error": "You don't have permission to complete production"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = CompleteProductionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        actual_quantity = serializer.validated_data['actual_quantity']
        remarks = serializer.validated_data.get('remarks', '')
        
        try:
            with transaction.atomic():
                finished_batch = order.complete_production(
                    actual_quantity=actual_quantity,
                    user=request.user
                )
                
                # Update remarks if provided
                if remarks:
                    order.remarks += f"\n{remarks}"
                    order.save()
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='COMPLETE_PRODUCTION',
                    instance=order,
                    remarks=f"Production completed: {order.order_number}. Produced: {actual_quantity}"
                )
            
            return Response({
                'message': 'Production completed successfully',
                'order': ProductionOrderSerializer(order).data,
                'finished_batch': FinishedGoodsBatchSerializer(finished_batch).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel production - releases reserved materials"""
        order = self.get_object()
        
        if not request.user.can_modify_production():
            return Response(
                {"error": "You don't have permission to cancel production"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = CancelProductionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        reason = serializer.validated_data['reason']
        
        try:
            with transaction.atomic():
                order.cancel_production(user=request.user, reason=reason)
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='CANCEL_PRODUCTION',
                    instance=order,
                    remarks=f"Production cancelled: {order.order_number}. Reason: {reason}"
                )
            
            return Response({
                'message': 'Production cancelled successfully',
                'order': ProductionOrderSerializer(order).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'])
    def in_progress(self, request):
        """Get orders currently in progress"""
        orders = self.get_queryset().filter(status=ProductionStatus.IN_PROGRESS)
        serializer = ProductionOrderListSerializer(orders, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def check_materials(self, request, pk=None):
        """Check material availability for production"""
        order = self.get_object()
        can_start, reason = order.can_start()
        
        # Get detailed material availability
        from inventory.models import InventoryStock, StockStatus
        
        materials = []
        for requirement in order.raw_material_consumptions.filter(is_deleted=False):
            available_stock = InventoryStock.objects.filter(
                product=requirement.raw_material_product,
                status=StockStatus.AVAILABLE,
                is_deleted=False
            ).aggregate(
                total=models.Sum('available_quantity')
            )['total'] or Decimal('0')
            
            materials.append({
                'product': requirement.raw_material_product.name,
                'required': float(requirement.planned_quantity),
                'available': float(available_stock),
                'sufficient': available_stock >= requirement.planned_quantity
            })
        
        return Response({
            'can_start': can_start,
            'reason': reason,
            'materials': materials
        })


class FinishedGoodsBatchViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Finished Goods Batch API
    
    Read-only - batches are created automatically from production
    """
    queryset = FinishedGoodsBatch.objects.filter(is_deleted=False)
    serializer_class = FinishedGoodsBatchSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'qc_status', 'production_order']
    search_fields = ['batch_number']
    ordering_fields = ['expiry_date', 'created_at']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def pending_qc(self, request):
        """Get batches pending QC"""
        batches = self.get_queryset().filter(qc_status=QCStatus.PENDING)
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available batches (QC passed)"""
        batches = self.get_queryset().filter(
            qc_status=QCStatus.PASS,
            available_quantity__gt=0
        ).order_by('expiry_date')
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def traceability(self, request, pk=None):
        """Get full traceability information"""
        batch = self.get_object()
        traceability_info = batch.get_traceability_info()
        
        return Response({
            'batch': FinishedGoodsBatchSerializer(batch).data,
            'traceability': traceability_info
        })
