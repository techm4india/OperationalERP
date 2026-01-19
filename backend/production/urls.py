"""
Production API URL Configuration
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductionOrderViewSet, FinishedGoodsBatchViewSet

router = DefaultRouter()
router.register(r'orders', ProductionOrderViewSet, basename='production-order')
router.register(r'finished-goods', FinishedGoodsBatchViewSet, basename='finished-goods')

urlpatterns = [
    path('', include(router.urls)),
]
