from django.urls import path
from . import dashboard_views

urlpatterns = [
    # Dashboard Endpoints (Phase 4)
    path('dashboard/ceo-kpis/', dashboard_views.ceo_kpis, name='ceo-kpis'),
    path('dashboard/operations-kpis/', dashboard_views.operations_kpis, name='operations-kpis'),
    path('dashboard/store-kpis/', dashboard_views.store_kpis, name='store-kpis'),
    path('dashboard/production-wastage/', dashboard_views.production_vs_wastage, name='production-wastage'),
    path('dashboard/stock-by-category/', dashboard_views.stock_by_category, name='stock-by-category'),
    path('tally-sync/statistics/', dashboard_views.tally_sync_statistics, name='tally-sync-statistics'),
]
