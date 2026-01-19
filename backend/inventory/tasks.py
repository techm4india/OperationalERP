"""
Celery Tasks for Inventory Management
Background jobs for expiry checks and alerts
"""

from celery import shared_task
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
import logging

logger = logging.getLogger('erp')


@shared_task
def check_expired_inventory():
    """
    Daily task to flag expired inventory
    Runs at midnight
    """
    from .models import InventoryStock, StockStatus
    
    today = timezone.now().date()
    
    # Find all non-expired stock that has now expired
    expired_stocks = InventoryStock.objects.filter(
        expiry_date__lt=today,
        status__in=[StockStatus.AVAILABLE, StockStatus.RESERVED],
        is_deleted=False
    )
    
    count = expired_stocks.count()
    
    # Update status to expired
    expired_stocks.update(status=StockStatus.EXPIRED)
    
    logger.info(f"Marked {count} inventory batches as expired")
    
    return {
        'task': 'check_expired_inventory',
        'expired_count': count,
        'date': str(today)
    }


@shared_task
def check_low_stock():
    """
    Periodic task to check low stock levels
    Runs every 6 hours
    """
    from products.models import Product
    from .models import InventoryStock, StockStatus
    
    low_stock_products = []
    
    # Check each active product
    for product in Product.objects.filter(is_active=True, is_deleted=False):
        current_stock = product.get_current_stock()
        
        if current_stock < product.minimum_stock_level:
            low_stock_products.append({
                'product_id': str(product.id),
                'product_name': product.name,
                'current_stock': float(current_stock),
                'minimum_stock': float(product.minimum_stock_level),
                'unit': product.unit_of_measure
            })
    
    logger.info(f"Found {len(low_stock_products)} products with low stock")
    
    # In production, this would send notifications/emails
    # For MVP, just log it
    
    return {
        'task': 'check_low_stock',
        'low_stock_count': len(low_stock_products),
        'products': low_stock_products
    }


@shared_task
def check_expiring_soon(days=30):
    """
    Task to identify stock expiring soon
    Can be triggered manually or scheduled
    """
    from .models import InventoryStock, StockStatus
    
    threshold_date = timezone.now().date() + timedelta(days=days)
    
    expiring_stocks = InventoryStock.objects.filter(
        expiry_date__lte=threshold_date,
        expiry_date__gt=timezone.now().date(),
        status=StockStatus.AVAILABLE,
        is_deleted=False
    ).select_related('product')
    
    expiring_list = []
    for stock in expiring_stocks:
        expiring_list.append({
            'product_name': stock.product.name,
            'batch_number': stock.batch_number,
            'expiry_date': str(stock.expiry_date),
            'days_remaining': stock.days_until_expiry(),
            'quantity': float(stock.available_quantity),
            'unit': stock.product.unit_of_measure
        })
    
    logger.info(f"Found {len(expiring_list)} batches expiring within {days} days")
    
    return {
        'task': 'check_expiring_soon',
        'days': days,
        'expiring_count': len(expiring_list),
        'batches': expiring_list
    }
