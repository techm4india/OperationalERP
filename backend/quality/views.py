"""
Quality API Views
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import QualityCheck, QCResult
from .serializers import QualityCheckSerializer
from core.models import log_audit


class QualityCheckViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Quality Check API
    
    Permissions:
    - CREATE: QC users only
    - LIST/RETRIEVE: All authenticated users
    - UPDATE/DELETE: Not allowed (immutable records)
    """
    queryset = QualityCheck.objects.filter(is_deleted=False)
    serializer_class = QualityCheckSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'qc_result', 'checked_by']
    search_fields = ['batch_number', 'remarks']
    ordering_fields = ['checked_at']
    ordering = ['-checked_at']
    
    def create(self, request, *args, **kwargs):
        """Create QC record"""
        # Check permission
        if not request.user.can_perform_qc():
            return Response(
                {"error": "Only QC users can perform quality checks"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        qc_check = serializer.save()
        
        # Audit log
        log_audit(
            user=request.user,
            action='QC_CHECK',
            instance=qc_check,
            new_values=serializer.data,
            remarks=f"QC {qc_check.get_qc_result_display()} for batch {qc_check.batch_number}"
        )
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get finished goods batches pending QC"""
        from production.models import FinishedGoodsBatch, QCStatus
        from production.serializers import FinishedGoodsBatchSerializer
        
        pending_batches = FinishedGoodsBatch.objects.filter(
            qc_status=QCStatus.PENDING,
            is_deleted=False
        ).order_by('created_at')
        
        serializer = FinishedGoodsBatchSerializer(pending_batches, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pass_rate(self, request):
        """Calculate QC pass rate statistics"""
        from django.db.models import Count, Q
        from datetime import timedelta
        from django.utils import timezone
        
        # Get date range from query params
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        stats = QualityCheck.objects.filter(
            checked_at__gte=start_date,
            is_deleted=False
        ).aggregate(
            total=Count('id'),
            passed=Count('id', filter=Q(qc_result=QCResult.PASS)),
            failed=Count('id', filter=Q(qc_result=QCResult.FAIL))
        )
        
        pass_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
        
        return Response({
            'period_days': days,
            'total_checks': stats['total'],
            'passed': stats['passed'],
            'failed': stats['failed'],
            'pass_rate_percentage': round(pass_rate, 2)
        })
    
    @action(detail=False, methods=['get'])
    def by_product(self, request):
        """QC statistics by product"""
        from django.db.models import Count, Q
        
        product_stats = QualityCheck.objects.filter(
            is_deleted=False
        ).values(
            'product__id',
            'product__name'
        ).annotate(
            total_checks=Count('id'),
            passed=Count('id', filter=Q(qc_result=QCResult.PASS)),
            failed=Count('id', filter=Q(qc_result=QCResult.FAIL))
        ).order_by('-total_checks')
        
        return Response(list(product_stats))
