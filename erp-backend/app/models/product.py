"""
Product Models - Master Data
Product catalog with categories
"""
from sqlalchemy import Column, String, Integer, Boolean, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.models.base import BaseModel


class ProductType(str, enum.Enum):
    """Product type classification"""
    RAW_MATERIAL = "RAW_MATERIAL"
    FINISHED_GOOD = "FINISHED_GOOD"


class UnitOfMeasure(str, enum.Enum):
    """Standard units of measure"""
    KG = "kg"
    LITER = "liter"
    PACKET = "packet"
    UNIT = "unit"
    BOX = "box"


class StorageType(str, enum.Enum):
    """Storage requirement"""
    NORMAL = "NORMAL"
    COLD_STORAGE = "COLD_STORAGE"


class ProductCategory(BaseModel):
    """
    Product Categories
    Examples: Frozen Vegetables, Frozen Snacks, Packaging Materials
    """
    __tablename__ = "product_categories"
    
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(String(500), nullable=True)


class Product(BaseModel):
    """
    Product Master - Single source of truth for all products
    Similar to Odoo product.product
    
    Handles both:
    - Raw Materials (corn, vegetables, packaging)
    - Finished Goods (frozen products)
    """
    __tablename__ = "products"
    
    name = Column(String(200), nullable=False, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    product_type = Column(SQLEnum(ProductType), nullable=False, index=True)
    category_id = Column(UUID(as_uuid=True), ForeignKey("product_categories.id"), nullable=True)
    unit_of_measure = Column(SQLEnum(UnitOfMeasure), nullable=False)
    shelf_life_days = Column(Integer, nullable=True)  # For expiry calculation
    tracking_enabled = Column(Boolean, default=True, nullable=False)  # Batch tracking
    storage_type = Column(SQLEnum(StorageType), default=StorageType.NORMAL, nullable=False)
    description = Column(String(1000), nullable=True)
    
    # Relationships
    category = relationship("ProductCategory", backref="products")
    
    def is_raw_material(self):
        return self.product_type == ProductType.RAW_MATERIAL
    
    def is_finished_good(self):
        return self.product_type == ProductType.FINISHED_GOOD
    
    def requires_cold_storage(self):
        return self.storage_type == StorageType.COLD_STORAGE
