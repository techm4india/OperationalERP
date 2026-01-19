"""
Celery Background Tasks for Workflows

Tasks:
1. Process Tally sync queue
2. Expiry alerts for frozen food
3. FEFO dispatch reminders
4. Stock level alerts
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import logging

logger = logging.getLogger('erp')


@shared_task
def process_tally_sync_queue():
    """
    Process pending Tally sync entries
    
    Runs every 5 minutes
    Processes batch of 20 entries per run
    """
    from .services import TallyIntegrationService
    
    stats = TallyIntegrationService.process_pending_entries(batch_size=20)
    
    logger.info(f"Tally sync processed: {stats}")
    
    return stats


@shared_task
def check_expiring_frozen_products():
    """
    Alert for frozen products expiring soon
    
    Runs daily at 8 AM
    
    Thresholds:
    - 7 days: URGENT
    - 15 days: WARNING
    - 30 days: INFO
    """
    from production.models import FinishedGoodsBatch, QCStatus
    
    today = timezone.now().date()
    
    # Critical: 7 days
    critical_date = today + timedelta(days=7)
    critical_batches = FinishedGoodsBatch.objects.filter(
        expiry_date__lte=critical_date,
        expiry_date__gt=today,
        qc_status=QCStatus.PASS,
        available_quantity__gt=0,
        is_deleted=False
    ).select_related('product')
    
    # Warning: 15 days
    warning_date = today + timedelta(days=15)
    warning_batches = FinishedGoodsBatch.objects.filter(
        expiry_date__lte=warning_date,
        expiry_date__gt=critical_date,
        qc_status=QCStatus.PASS,
        available_quantity__gt=0,
        is_deleted=False
    ).select_related('product')
    
    # Info: 30 days
    info_date = today + timedelta(days=30)
    info_batches = FinishedGoodsBatch.objects.filter(
        expiry_date__lte=info_date,
        expiry_date__gt=warning_date,
        qc_status=QCStatus.PASS,
        available_quantity__gt=0,
        is_deleted=False
    ).select_related('product')
    
    alert_data = {
        'critical': [],
        'warning': [],
        'info': []
    }
    
    for batch in critical_batches:
        alert_data['critical'].append({
            'product': batch.product.name,
            'batch_number': batch.batch_number,
            'expiry_date': str(batch.expiry_date),
            'days_remaining': (batch.expiry_date - today).days,
            'quantity': float(batch.available_quantity),
            'unit': batch.product.unit_of_measure
        })
    
    for batch in warning_batches:
        alert_data['warning'].append({
            'product': batch.product.name,
            'batch_number': batch.batch_number,
            'expiry_date': str(batch.expiry_date),
            'days_remaining': (batch.expiry_date - today).days,
            'quantity': float(batch.available_quantity)
        })
    
    for batch in info_batches:
        alert_data['info'].append({
            'product': batch.product.name,
            'batch_number': batch.batch_number,
            'expiry_date': str(batch.expiry_date),
            'days_remaining': (batch.expiry_date - today).days,
            'quantity': float(batch.available_quantity)
        })
    
    logger.info(f"Expiry alert check completed: {len(alert_data['critical'])} critical, "
                f"{len(alert_data['warning'])} warning, {len(alert_data['info'])} info")
    
    # In production, send email/SMS alerts here
    # For now, just log it
    
    return alert_data


@shared_task
def check_cold_storage_compliance():
    """
    Check cold storage items for compliance
    
    Runs twice daily (morning and evening)
    
    Checks:
    - Cold storage items in normal warehouse
    - Normal items in cold storage (space wastage)
    """
    from products.models import Product, ProductType, StorageType as ProductStorageType
    from inventory.models import InventoryStock
    from workflows.models import StorageType as LocationStorageType
    
    issues = {
        'misplaced_cold_items': [],
        'space_wastage': []
    }
    
    # Check for cold storage products in wrong location
    cold_storage_products = Product.objects.filter(
        storage_type=ProductStorageType.COLD_STORAGE,
        is_active=True,
        is_deleted=False
    )
    
    for product in cold_storage_products:
        # Check inventory stock locations
        wrong_location_stock = InventoryStock.objects.filter(
            product=product,
            is_deleted=False
        ).exclude(
            storage_location__icontains='COLD'
        ).exclude(
            storage_location__icontains='FREEZER'
        )
        
        for stock in wrong_location_stock:
            issues['misplaced_cold_items'].append({
                'product': product.name,
                'batch': stock.batch_number,
                'current_location': stock.storage_location,
                'required_storage': 'Cold Storage',
                'quantity': float(stock.available_quantity)
            })
    
    logger.info(f"Cold storage compliance check: {len(issues['misplaced_cold_items'])} issues found")
    
    return issues


@shared_task
def retry_failed_tally_sync():
    """
    Retry failed Tally sync entries
    
    Runs every hour
    Only retries entries that haven't exceeded max_retries
    """
    from .services import TallyIntegrationService
    
    stats = TallyIntegrationService.retry_failed_entries()
    
    logger.info(f"Tally sync retry: {stats}")
    
    return stats


@shared_task
def generate_fefo_dispatch_recommendations():
    """
    Generate FEFO dispatch recommendations
    
    Runs daily at 9 AM
    Suggests products to prioritize for dispatch
    """
    from production.models import FinishedGoodsBatch, QCStatus
    from django.db.models import Sum
    
    today = timezone.now().date()
    priority_date = today + timedelta(days=15)  # 15 days threshold
    
    # Get products with batches expiring soon
    expiring_products = FinishedGoodsBatch.objects.filter(
        expiry_date__lte=priority_date,
        expiry_date__gt=today,
        qc_status=QCStatus.PASS,
        available_quantity__gt=0,
        is_deleted=False
    ).values(
        'product__id',
        'product__name'
    ).annotate(
        total_expiring=Sum('available_quantity'),
        earliest_expiry=models.Min('expiry_date')
    ).order_by('earliest_expiry')
    
    recommendations = []
    for item in expiring_products:
        recommendations.append({
            'product': item['product__name'],
            'total_quantity_expiring': float(item['total_expiring']),
            'earliest_expiry': str(item['earliest_expiry']),
            'days_to_earliest_expiry': (item['earliest_expiry'] - today).days,
            'priority': 'HIGH' if (item['earliest_expiry'] - today).days <= 7 else 'MEDIUM'
        })
    
    logger.info(f"FEFO recommendations generated: {len(recommendations)} products")
    
    return recommendations


@shared_task
def update_tally_sync_statistics():
    """
    Update Tally sync statistics
    
    Runs every 30 minutes
    Provides dashboard data
    """
    from .models import TallySyncQueue, TallySyncStatus
    from django.db.models import Count, Q
    from datetime import datetime, timedelta
    
    now = timezone.now()
    last_24h = now - timedelta(hours=24)
    
    stats = TallySyncQueue.objects.filter(
        created_at__gte=last_24h
    ).aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(status=TallySyncStatus.PENDING)),
        success=Count('id', filter=Q(status=TallySyncStatus.SUCCESS)),
        failed=Count('id', filter=Q(status=TallySyncStatus.FAILED)),
        manual_review=Count('id', filter=Q(status=TallySyncStatus.MANUAL_REVIEW))
    )
    
    # Calculate success rate
    if stats['total'] > 0:
        stats['success_rate'] = (stats['success'] / stats['total'] * 100)
    else:
        stats['success_rate'] = 0
    
    logger.info(f"Tally sync stats (24h): {stats}")
    
    return stats
