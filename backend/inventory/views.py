"""
Inventory API Views
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.utils import timezone
from datetime import timedelta

from .models import RawMaterialReceipt, InventoryStock, StockStatus
from .serializers import (
    RawMaterialReceiptSerializer,
    InventoryStockSerializer,
    StockMovementSerializer
)
from core.models import UserRole, log_audit


class RawMaterialReceiptViewSet(viewsets.ModelViewSet):
    """
    Raw Material Receipt API
    
    Permissions:
    - CREATE: Store users and Admins
    - LIST/RETRIEVE: All authenticated users
    - UPDATE/DELETE: Admin only (corrections)
    """
    queryset = RawMaterialReceipt.objects.filter(is_deleted=False)
    serializer_class = RawMaterialReceiptSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'supplier_name', 'received_date', 'batch_number']
    search_fields = ['batch_number', 'supplier_name', 'reference_document']
    ordering_fields = ['received_date', 'expiry_date', 'created_at']
    ordering = ['-received_date']
    
    def perform_create(self, serializer):
        """Create receipt with permissions check"""
        user = self.request.user
        
        if not user.can_modify_inventory():
            raise PermissionError("You don't have permission to create receipts")
        
        with transaction.atomic():
            receipt = serializer.save(created_by=user)
            
            # Audit log
            log_audit(
                user=user,
                action='CREATE_RECEIPT',
                instance=receipt,
                new_values=serializer.data,
                remarks=f"Raw material receipt created: Batch {receipt.batch_number}"
            )
    
    def perform_update(self, serializer):
        """Update receipt (admin only, for corrections)"""
        user = self.request.user
        
        if user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can update receipts")
        
        old_data = RawMaterialReceiptSerializer(serializer.instance).data
        receipt = serializer.save()
        
        # Audit log
        log_audit(
            user=user,
            action='UPDATE_RECEIPT',
            instance=receipt,
            old_values=old_data,
            new_values=serializer.data,
            remarks="Receipt updated (correction)"
        )
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """Get receipts expiring within 30 days"""
        threshold_date = timezone.now().date() + timedelta(days=30)
        
        receipts = self.get_queryset().filter(
            expiry_date__lte=threshold_date,
            expiry_date__gt=timezone.now().date()
        ).order_by('expiry_date')
        
        serializer = self.get_serializer(receipts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_supplier(self, request):
        """Group receipts by supplier"""
        supplier_name = request.query_params.get('supplier')
        
        if not supplier_name:
            return Response(
                {"error": "supplier query parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        receipts = self.get_queryset().filter(
            supplier_name__icontains=supplier_name
        ).order_by('-received_date')
        
        serializer = self.get_serializer(receipts, many=True)
        return Response(serializer.data)


class InventoryStockViewSet(viewsets.ModelViewSet):
    """
    Inventory Stock API
    
    Permissions:
    - LIST/RETRIEVE: All authenticated users
    - UPDATE: Admin only (manual corrections)
    - CREATE/DELETE: Not allowed (managed by system)
    """
    queryset = InventoryStock.objects.filter(is_deleted=False)
    serializer_class = InventoryStockSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'status', 'storage_location']
    search_fields = ['batch_number', 'storage_location']
    ordering_fields = ['expiry_date', 'available_quantity', 'created_at']
    ordering = ['expiry_date']
    
    def get_queryset(self):
        """Optionally filter by available stock"""
        queryset = super().get_queryset()
        
        # Filter by availability
        available_only = self.request.query_params.get('available_only')
        if available_only == 'true':
            queryset = queryset.filter(
                status=StockStatus.AVAILABLE,
                available_quantity__gt=0
            )
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """Prevent manual creation"""
        return Response(
            {"error": "Inventory stock is created automatically from raw material receipts"},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
    
    def destroy(self, request, *args, **kwargs):
        """Prevent deletion"""
        return Response(
            {"error": "Inventory stock cannot be deleted manually"},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
    
    def perform_update(self, serializer):
        """Allow admin to make corrections"""
        user = self.request.user
        
        if user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can update inventory stock")
        
        old_data = InventoryStockSerializer(serializer.instance).data
        stock = serializer.save()
        
        # Audit log
        log_audit(
            user=user,
            action='UPDATE_STOCK',
            instance=stock,
            old_values=old_data,
            new_values=serializer.data,
            remarks="Stock updated manually (correction)"
        )
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get all available stock"""
        stocks = self.get_queryset().filter(
            status=StockStatus.AVAILABLE,
            available_quantity__gt=0
        ).order_by('expiry_date')  # FEFO: First Expiry, First Out
        
        serializer = self.get_serializer(stocks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def expired(self, request):
        """Get all expired stock"""
        stocks = self.get_queryset().filter(
            status=StockStatus.EXPIRED
        ).order_by('expiry_date')
        
        serializer = self.get_serializer(stocks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """Get stock expiring within specified days (default 30)"""
        days = int(request.query_params.get('days', 30))
        threshold_date = timezone.now().date() + timedelta(days=days)
        
        stocks = self.get_queryset().filter(
            expiry_date__lte=threshold_date,
            expiry_date__gt=timezone.now().date(),
            status=StockStatus.AVAILABLE
        ).order_by('expiry_date')
        
        serializer = self.get_serializer(stocks, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reserve(self, request, pk=None):
        """Reserve stock for production"""
        stock = self.get_object()
        serializer = StockMovementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        remarks = serializer.validated_data.get('remarks', '')
        
        try:
            with transaction.atomic():
                stock.reserve_quantity(quantity)
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='RESERVE_STOCK',
                    instance=stock,
                    remarks=f"Reserved {quantity} {stock.product.unit_of_measure}. {remarks}"
                )
            
            return Response({
                'message': 'Stock reserved successfully',
                'stock': InventoryStockSerializer(stock).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def release(self, request, pk=None):
        """Release reserved stock"""
        stock = self.get_object()
        serializer = StockMovementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        remarks = serializer.validated_data.get('remarks', '')
        
        try:
            with transaction.atomic():
                stock.release_reservation(quantity)
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='RELEASE_STOCK',
                    instance=stock,
                    remarks=f"Released {quantity} {stock.product.unit_of_measure}. {remarks}"
                )
            
            return Response({
                'message': 'Stock released successfully',
                'stock': InventoryStockSerializer(stock).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'])
    def stock_summary(self, request):
        """Get stock summary by product"""
        from django.db.models import Sum, Count
        
        summary = self.get_queryset().values(
            'product__id',
            'product__name',
            'product__unit_of_measure'
        ).annotate(
            total_available=Sum('available_quantity'),
            total_reserved=Sum('reserved_quantity'),
            batch_count=Count('id')
        ).order_by('product__name')
        
        return Response(list(summary))
