"""
Dashboard API Endpoints for Phase 4

These endpoints provide aggregated data for real-time dashboards.
Optimized for performance with minimal database queries.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, F, Q, Avg
from django.utils import timezone
from datetime import timedelta

from inventory.models import InventoryStock
from production.models import ProductionOrder, FinishedGoodsBatch
from quality.models import QualityCheck
from workflows.models import TallySyncQueue


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ceo_kpis(request):
    """
    CEO Dashboard KPIs
    
    Returns:
    - Total raw material stock
    - Total finished goods stock
    - Batches expiring (30 days)
    - Today's production output
    - QC failed / blocked batches
    - Pending Tally sync events
    """
    today = timezone.now().date()
    thirty_days_later = today + timedelta(days=30)
    
    # Raw Material Stock
    raw_stock = InventoryStock.objects.filter(
        product__product_type='RAW_MATERIAL',
        status='AVAILABLE'
    ).aggregate(
        total=Sum('available_quantity')
    )['total'] or 0
    
    # Finished Goods Stock
    finished_stock = InventoryStock.objects.filter(
        product__product_type='FINISHED_GOOD',
        status='AVAILABLE'
    ).aggregate(
        total=Sum('available_quantity')
    )['total'] or 0
    
    # Expiring Batches (30 days)
    expiring_count = InventoryStock.objects.filter(
        expiry_date__lte=thirty_days_later,
        expiry_date__gte=today,
        status='AVAILABLE'
    ).count()
    
    # Today's Production
    today_production = ProductionOrder.objects.filter(
        production_date=today,
        status='COMPLETED'
    ).aggregate(
        total=Sum('actual_quantity')
    )['total'] or 0
    
    # QC Failed
    qc_failed = FinishedGoodsBatch.objects.filter(
        qc_status='FAIL'
    ).count()
    
    # Pending Tally Sync
    pending_sync = TallySyncQueue.objects.filter(
        status='PENDING'
    ).count()
    
    return Response({
        'raw_material_stock': float(raw_stock),
        'finished_goods_stock': float(finished_stock),
        'expiring_batches_30_days': expiring_count,
        'today_production': float(today_production),
        'qc_failed_count': qc_failed,
        'pending_tally_sync': pending_sync,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def operations_kpis(request):
    """
    Operations Dashboard KPIs
    
    Returns:
    - In-progress production orders
    - Completed today
    - Average yield %
    - Raw material alerts
    """
    today = timezone.now().date()
    
    in_progress = ProductionOrder.objects.filter(
        status='IN_PROGRESS'
    ).count()
    
    today_orders = ProductionOrder.objects.filter(
        production_date=today
    )
    
    completed_today = today_orders.filter(status='COMPLETED').count()
    
    # Average yield (actual / planned * 100)
    avg_yield = today_orders.filter(
        status='COMPLETED'
    ).aggregate(
        avg_yield=Avg(F('actual_quantity') * 100.0 / F('planned_quantity'))
    )['avg_yield'] or 0
    
    # Raw material alerts (low stock - placeholder logic)
    low_stock_alerts = 0
    
    return Response({
        'in_progress_orders': in_progress,
        'completed_today': completed_today,
        'average_yield': float(avg_yield),
        'raw_material_alerts': low_stock_alerts,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def store_kpis(request):
    """
    Store Dashboard KPIs
    
    Returns:
    - Total stock
    - Expiring (7/15/30 days)
    - Low stock alerts
    """
    today = timezone.now().date()
    
    total_stock = InventoryStock.objects.filter(
        status='AVAILABLE'
    ).aggregate(
        total=Sum('available_quantity')
    )['total'] or 0
    
    expiring_7 = InventoryStock.objects.filter(
        expiry_date__lte=today + timedelta(days=7),
        expiry_date__gte=today,
        status='AVAILABLE'
    ).count()
    
    expiring_15 = InventoryStock.objects.filter(
        expiry_date__lte=today + timedelta(days=15),
        expiry_date__gt=today + timedelta(days=7),
        status='AVAILABLE'
    ).count()
    
    expiring_30 = InventoryStock.objects.filter(
        expiry_date__lte=today + timedelta(days=30),
        expiry_date__gt=today + timedelta(days=15),
        status='AVAILABLE'
    ).count()
    
    return Response({
        'total_stock': float(total_stock),
        'expiring_7_days': expiring_7,
        'expiring_15_days': expiring_15,
        'expiring_30_days': expiring_30,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def production_vs_wastage(request):
    """
    Production vs Wastage Chart Data
    
    Returns 7-day or custom day range data
    """
    days = int(request.GET.get('days', 7))
    today = timezone.now().date()
    start_date = today - timedelta(days=days - 1)
    
    data = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        orders = ProductionOrder.objects.filter(
            production_date=date,
            status='COMPLETED'
        ).aggregate(
            production=Sum('actual_quantity'),
            wastage=Sum('wastage_quantity')
        )
        
        data.append({
            'date': date.strftime('%a') if days <= 7 else date.strftime('%m/%d'),
            'production': float(orders['production'] or 0),
            'wastage': float(orders['wastage'] or 0),
        })
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_by_category(request):
    """
    Stock by Product Category (Pie Chart)
    
    Returns finished goods distribution
    """
    products = InventoryStock.objects.filter(
        product__product_type='FINISHED_GOOD',
        status='AVAILABLE'
    ).values(
        'product__name'
    ).annotate(
        total_quantity=Sum('available_quantity')
    )
    
    # Assign colors
    colors = ['#2FBF71', '#F59E0B', '#EF4444', '#3B82F6', '#8B5CF6', '#EC4899']
    
    data = []
    for index, item in enumerate(products):
        data.append({
            'name': item['product__name'],
            'value': float(item['total_quantity']),
            'color': colors[index % len(colors)]
        })
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tally_sync_statistics(request):
    """
    Tally Sync Statistics
    
    Returns pending, success, failed counts
    """
    stats = TallySyncQueue.objects.values('status').annotate(
        count=Count('id')
    )
    
    result = {
        'pending': 0,
        'success': 0,
        'failed': 0,
    }
    
    for stat in stats:
        result[stat['status'].lower()] = stat['count']
    
    return Response(result)
