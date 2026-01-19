"""
URL Configuration for Operational ERP
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # Authentication (v1 API)
    path('api/v1/', include('core.urls')),
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # API endpoints
    path('api/products/', include('products.urls')),
    path('api/inventory/', include('inventory.urls')),
    path('api/production/', include('production.urls')),
    path('api/quality/', include('quality.urls')),
    path('api/workflows/', include('workflows.urls')),
]

# Admin site configuration
admin.site.site_header = "Operational ERP Administration"
admin.site.site_title = "ERP Admin Portal"
admin.site.index_title = "Food Manufacturing Operations"
