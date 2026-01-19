"""
Product API Views
REST endpoints for product management
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q

from .models import Product, ProductCategory
from .serializers import (
    ProductSerializer,
    ProductListSerializer,
    ProductCategorySerializer
)
from core.models import UserRole, log_audit


class ProductPermission:
    """
    Custom permission logic for products
    - Managers: Read-only
    - Store/Production/QC users: Read + limited write
    - Admin: Full access
    """
    @staticmethod
    def can_create(user):
        return user.role in [UserRole.ADMIN, UserRole.STORE_USER]
    
    @staticmethod
    def can_update(user):
        return user.role in [UserRole.ADMIN, UserRole.STORE_USER]
    
    @staticmethod
    def can_delete(user):
        return user.role == UserRole.ADMIN


class ProductViewSet(viewsets.ModelViewSet):
    """
    Product CRUD API with filtering and search
    
    Permissions:
    - LIST/RETRIEVE: All authenticated users
    - CREATE/UPDATE: Store users and Admins
    - DELETE: Admin only
    """
    queryset = Product.objects.filter(is_deleted=False)
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product_type', 'category', 'storage_type', 'is_active']
    search_fields = ['name', 'internal_reference', 'barcode', 'description']
    ordering_fields = ['name', 'created_at', 'product_type']
    ordering = ['name']
    
    def get_serializer_class(self):
        """Use lightweight serializer for list view"""
        if self.action == 'list':
            return ProductListSerializer
        return ProductSerializer
    
    def perform_create(self, serializer):
        """Create product with audit logging"""
        if not ProductPermission.can_create(self.request.user):
            raise PermissionError("You don't have permission to create products")
        
        product = serializer.save(created_by=self.request.user)
        
        # Audit log
        log_audit(
            user=self.request.user,
            action='CREATE',
            instance=product,
            new_values=serializer.data,
            remarks=f"Product '{product.name}' created"
        )
    
    def perform_update(self, serializer):
        """Update product with audit logging"""
        if not ProductPermission.can_update(self.request.user):
            raise PermissionError("You don't have permission to update products")
        
        old_data = ProductSerializer(serializer.instance).data
        product = serializer.save()
        
        # Audit log
        log_audit(
            user=self.request.user,
            action='UPDATE',
            instance=product,
            old_values=old_data,
            new_values=serializer.data,
            remarks=f"Product '{product.name}' updated"
        )
    
    def perform_destroy(self, instance):
        """Soft delete with validation"""
        if not ProductPermission.can_delete(self.request.user):
            raise PermissionError("Only admins can delete products")
        
        # Check if can be deleted
        can_delete, reason = instance.can_delete()
        if not can_delete:
            raise ValidationError(f"Cannot delete product: {reason}")
        
        # Soft delete
        instance.soft_delete(user=self.request.user)
        
        # Audit log
        log_audit(
            user=self.request.user,
            action='DELETE',
            instance=instance,
            remarks=f"Product '{instance.name}' deleted"
        )
    
    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get products with stock below minimum level"""
        low_stock_products = []
        
        for product in self.get_queryset().filter(is_active=True):
            if product.is_below_minimum_stock():
                serializer = ProductListSerializer(product)
                data = serializer.data
                data['minimum_stock'] = float(product.minimum_stock_level)
                low_stock_products.append(data)
        
        return Response(low_stock_products)
    
    @action(detail=False, methods=['get'])
    def raw_materials(self, request):
        """Get all active raw materials"""
        queryset = self.get_queryset().filter(
            product_type=ProductType.RAW_MATERIAL,
            is_active=True
        )
        serializer = ProductListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def finished_goods(self, request):
        """Get all active finished goods"""
        queryset = self.get_queryset().filter(
            product_type=ProductType.FINISHED_GOOD,
            is_active=True
        )
        serializer = ProductListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def stock_info(self, request, pk=None):
        """Get detailed stock information for a product"""
        product = self.get_object()
        
        # Get all inventory batches
        from inventory.serializers import InventoryStockSerializer
        batches = product.inventory_stocks.filter(
            is_deleted=False
        ).order_by('expiry_date')
        
        return Response({
            'product': ProductSerializer(product).data,
            'total_stock': float(product.get_current_stock()),
            'is_low_stock': product.is_below_minimum_stock(),
            'batches': InventoryStockSerializer(batches, many=True).data
        })


class ProductCategoryViewSet(viewsets.ModelViewSet):
    """Product category management API"""
    queryset = ProductCategory.objects.filter(is_active=True)
    serializer_class = ProductCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering = ['name']
