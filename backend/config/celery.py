"""
Celery configuration for background tasks
Used for: expiry checks, low stock alerts, scheduled reports
"""

import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('operational_erp')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Periodic tasks configuration
app.conf.beat_schedule = {
    # Inventory management (Phase 2)
    'check-expired-inventory': {
        'task': 'inventory.tasks.check_expired_inventory',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
    'check-low-stock': {
        'task': 'inventory.tasks.check_low_stock',
        'schedule': crontab(hour='*/6'),  # Every 6 hours
    },
    
    # Tally integration (Phase 3)
    'process-tally-sync-queue': {
        'task': 'workflows.tasks.process_tally_sync_queue',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'retry-failed-tally-sync': {
        'task': 'workflows.tasks.retry_failed_tally_sync',
        'schedule': crontab(minute=0, hour='*'),  # Every hour
    },
    
    # Frozen food alerts (Phase 3)
    'check-expiring-frozen-products': {
        'task': 'workflows.tasks.check_expiring_frozen_products',
        'schedule': crontab(hour=8, minute=0),  # Daily at 8 AM
    },
    'check-cold-storage-compliance': {
        'task': 'workflows.tasks.check_cold_storage_compliance',
        'schedule': crontab(hour='8,18', minute=0),  # 8 AM and 6 PM
    },
    'generate-fefo-dispatch-recommendations': {
        'task': 'workflows.tasks.generate_fefo_dispatch_recommendations',
        'schedule': crontab(hour=9, minute=0),  # Daily at 9 AM
    },
    
    # Statistics (Phase 3)
    'update-tally-sync-statistics': {
        'task': 'workflows.tasks.update_tally_sync_statistics',
        'schedule': crontab(minute='*/30'),  # Every 30 minutes
    },
}
