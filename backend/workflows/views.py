"""
Workflow API Views
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.db.models import Sum, Q

from .models import (
    BOMTemplate, DispatchOrder, TallySyncQueue, StockMovementLedger,
    DispatchStatus, TallySyncStatus
)
from .serializers import (
    BOMTemplateSerializer, DispatchOrderSerializer, DispatchOrderCreateSerializer,
    TallySyncQueueSerializer, StockMovementLedgerSerializer,
    FEFOSuggestionSerializer, DispatchLineSerializer
)
from .services import FEFODispatchHelper, TallyIntegrationService
from core.models import UserRole, log_audit
from products.models import Product
from production.models import FinishedGoodsBatch


class BOMTemplateViewSet(viewsets.ModelViewSet):
    """
    BOM Template API
    
    Product-specific Bill of Materials for frozen food manufacturing
    """
    queryset = BOMTemplate.objects.filter(is_deleted=False, is_active=True)
    serializer_class = BOMTemplateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['finished_product', 'is_active']
    search_fields = ['name', 'version']
    ordering = ['finished_product__name', '-version']
    
    def get_serializer_context(self):
        """Add output_quantity to context for calculations"""
        context = super().get_serializer_context()
        context['output_quantity'] = float(self.request.query_params.get('output_quantity', 100))
        return context
    
    @action(detail=True, methods=['get'])
    def calculate_requirements(self, request, pk=None):
        """
        Calculate raw material requirements for given output quantity
        
        Query params:
        - output_quantity: Desired finished product quantity
        """
        bom = self.get_object()
        output_quantity = float(request.query_params.get('output_quantity', 100))
        
        requirements = []
        for line in bom.bom_lines.filter(is_deleted=False):
            required_qty = line.calculate_required_quantity(output_quantity)
            requirements.append({
                'raw_material': line.raw_material.name,
                'unit': line.raw_material.unit_of_measure,
                'quantity_per_unit': float(line.quantity_per_unit),
                'wastage_percentage': float(line.wastage_percentage),
                'required_quantity': float(required_qty),
                'is_optional': line.is_optional
            })
        
        return Response({
            'bom': bom.name,
            'finished_product': bom.finished_product.name,
            'output_quantity': output_quantity,
            'expected_yield_percentage': float(bom.expected_yield_percentage),
            'total_input_needed': float(bom.get_total_input_quantity(output_quantity)),
            'requirements': requirements
        })


class DispatchOrderViewSet(viewsets.ModelViewSet):
    """
    Dispatch Order API
    
    WORKFLOW: DRAFT → APPROVED → RESERVED → PACKED → DISPATCHED
    
    Permissions:
    - CREATE: Store users, Production users, Admins
    - APPROVE: Managers, Admins
    - DISPATCH: Store users, Admins
    """
    queryset = DispatchOrder.objects.filter(is_deleted=False)
    serializer_class = DispatchOrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'customer_name', 'dispatch_date']
    search_fields = ['dispatch_number', 'customer_name', 'vehicle_number']
    ordering_fields = ['dispatch_date', 'created_at']
    ordering = ['-dispatch_date']
    
    def perform_create(self, serializer):
        """Create dispatch order with lines"""
        user = self.request.user
        
        dispatch = serializer.save(created_by=user)
        
        # Audit log
        log_audit(
            user=user,
            action='CREATE_DISPATCH',
            instance=dispatch,
            new_values=serializer.data,
            remarks=f"Dispatch order {dispatch.dispatch_number} created"
        )
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        Approve dispatch (MANAGER only)
        DRAFT → APPROVED
        """
        dispatch = self.get_object()
        user = request.user
        
        if not user.role in [UserRole.MANAGER, UserRole.ADMIN]:
            return Response(
                {"error": "Only managers can approve dispatches"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            with transaction.atomic():
                dispatch.approve(user)
                
                # Audit log
                log_audit(
                    user=user,
                    action='APPROVE_DISPATCH',
                    instance=dispatch,
                    remarks=f"Dispatch {dispatch.dispatch_number} approved"
                )
            
            return Response({
                'message': 'Dispatch approved successfully',
                'dispatch': DispatchOrderSerializer(dispatch).data
            })
        except ValidationError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def reserve_stock(self, request, pk=None):
        """
        Reserve inventory for dispatch (FEFO logic)
        APPROVED → RESERVED
        """
        dispatch = self.get_object()
        
        try:
            with transaction.atomic():
                dispatch.reserve_stock()
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='RESERVE_DISPATCH_STOCK',
                    instance=dispatch,
                    remarks=f"Stock reserved for dispatch {dispatch.dispatch_number}"
                )
            
            return Response({
                'message': 'Stock reserved successfully',
                'dispatch': DispatchOrderSerializer(dispatch).data
            })
        except ValidationError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def mark_dispatched(self, request, pk=None):
        """
        Mark as dispatched and sync to Tally
        RESERVED/PACKED → DISPATCHED
        """
        dispatch = self.get_object()
        
        try:
            with transaction.atomic():
                dispatch.mark_dispatched(request.user)
                
                # Audit log
                log_audit(
                    user=request.user,
                    action='COMPLETE_DISPATCH',
                    instance=dispatch,
                    remarks=f"Dispatch {dispatch.dispatch_number} completed. Tally sync queued."
                )
            
            return Response({
                'message': 'Dispatch completed successfully. Tally sync queued.',
                'dispatch': DispatchOrderSerializer(dispatch).data
            })
        except ValidationError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def fefo_suggestion(self, request):
        """
        Get FEFO dispatch suggestions for product
        
        Request body:
        {
            "product_id": "uuid",
            "required_quantity": 100
        }
        """
        serializer = FEFOSuggestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        product_id = serializer.validated_data['product_id']
        required_quantity = serializer.validated_data['required_quantity']
        
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        suggestions = FEFODispatchHelper.suggest_batches_for_dispatch(
            product=product,
            required_quantity=required_quantity
        )
        
        return Response(suggestions)
    
    @action(detail=False, methods=['get'])
    def pending_approval(self, request):
        """Get dispatches pending manager approval"""
        pending = self.get_queryset().filter(status=DispatchStatus.DRAFT)
        serializer = self.get_serializer(pending, many=True)
        return Response(serializer.data)


class TallySyncQueueViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Tally Sync Queue API (Read-only with retry action)
    
    Permissions:
    - LIST/RETRIEVE: All authenticated users
    - RETRY: Admin only
    """
    queryset = TallySyncQueue.objects.all()
    serializer_class = TallySyncQueueSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['event_type', 'status']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """
        Retry failed sync (ADMIN only)
        """
        if request.user.role != UserRole.ADMIN:
            return Response(
                {"error": "Only admins can retry sync"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        sync_entry = self.get_object()
        
        if sync_entry.status not in [TallySyncStatus.FAILED, TallySyncStatus.MANUAL_REVIEW]:
            return Response(
                {"error": f"Cannot retry sync in {sync_entry.get_status_display()} status"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Reset to pending
        sync_entry.status = TallySyncStatus.PENDING
        sync_entry.save()
        
        # Attempt immediate sync
        try:
            success = TallyIntegrationService._sync_to_tally(sync_entry)
            if success:
                sync_entry.mark_success()
                message = "Sync successful"
            else:
                sync_entry.mark_failed("Retry failed")
                message = "Sync failed. Will retry automatically."
        except Exception as e:
            sync_entry.mark_failed(str(e))
            message = f"Sync failed: {str(e)}"
        
        return Response({
            'message': message,
            'sync_entry': TallySyncQueueSerializer(sync_entry).data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get Tally sync statistics"""
        stats = {
            'pending': TallySyncQueue.objects.filter(status=TallySyncStatus.PENDING).count(),
            'success': TallySyncQueue.objects.filter(status=TallySyncStatus.SUCCESS).count(),
            'failed': TallySyncQueue.objects.filter(status=TallySyncStatus.FAILED).count(),
            'manual_review': TallySyncQueue.objects.filter(status=TallySyncStatus.MANUAL_REVIEW).count(),
        }
        
        # Success rate
        total = sum(stats.values())
        stats['success_rate'] = (stats['success'] / total * 100) if total > 0 else 0
        
        return Response(stats)


class StockMovementLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Stock Movement Ledger API (Read-only)
    
    Complete audit trail of all stock movements
    Immutable records for compliance
    """
    queryset = StockMovementLedger.objects.filter(is_deleted=False)
    serializer_class = StockMovementLedgerSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'batch_number', 'movement_type']
    search_fields = ['batch_number', 'reference_number']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def by_batch(self, request):
        """
        Get all movements for a specific batch
        
        Query params:
        - batch_number: Batch number to trace
        """
        batch_number = request.query_params.get('batch_number')
        
        if not batch_number:
            return Response(
                {"error": "batch_number query parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        movements = self.get_queryset().filter(
            batch_number=batch_number
        ).order_by('created_at')
        
        serializer = self.get_serializer(movements, many=True)
        
        # Calculate running balance
        running_balance = 0
        result = []
        for movement_data in serializer.data:
            running_balance += float(movement_data['quantity'])
            movement_data['running_balance'] = running_balance
            result.append(movement_data)
        
        return Response({
            'batch_number': batch_number,
            'movements': result,
            'final_balance': running_balance
        })
    
    @action(detail=False, methods=['get'])
    def traceability_report(self, request):
        """
        Complete traceability: Raw materials → Finished goods
        
        Query params:
        - finished_batch_number: Finished goods batch to trace back
        """
        finished_batch_number = request.query_params.get('finished_batch_number')
        
        if not finished_batch_number:
            return Response(
                {"error": "finished_batch_number query parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            finished_batch = FinishedGoodsBatch.objects.get(
                batch_number=finished_batch_number,
                is_deleted=False
            )
        except FinishedGoodsBatch.DoesNotExist:
            return Response(
                {"error": "Finished goods batch not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get traceability info
        traceability = finished_batch.get_traceability_info()
        
        # Enhance with stock movement details
        production_order = finished_batch.production_order
        raw_material_movements = StockMovementLedger.objects.filter(
            reference_type='ProductionOrder',
            reference_id=production_order.id,
            movement_type='PRODUCTION_CONSUMPTION'
        )
        
        traceability['raw_material_movements'] = StockMovementLedgerSerializer(
            raw_material_movements,
            many=True
        ).data
        
        return Response(traceability)
