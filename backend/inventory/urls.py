"""
Inventory API URL Configuration
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RawMaterialReceiptViewSet, InventoryStockViewSet

router = DefaultRouter()
router.register(r'receipts', RawMaterialReceiptViewSet, basename='receipt')
router.register(r'stock', InventoryStockViewSet, basename='stock')

urlpatterns = [
    path('', include(router.urls)),
]
