"""
Pydantic schemas for request/response validation.
"""

from app.schemas.product import (
    ProductCreate,
    ProductRead,
    ProductUpdate,
    ProductListResponse,
)
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.schemas.supplier import SupplierCreate, SupplierRead, SupplierUpdate
from app.schemas.stock_movement import StockMovementCreate, StockMovementRead
from app.schemas.alert import AlertRead
from app.schemas.user import UserCreate, UserRead, Token, TokenData
from app.schemas.report import RestockReportItem, RestockReport

__all__ = [
    "ProductCreate", "ProductRead", "ProductUpdate", "ProductListResponse",
    "CategoryCreate", "CategoryRead", "CategoryUpdate",
    "SupplierCreate", "SupplierRead", "SupplierUpdate",
    "StockMovementCreate", "StockMovementRead",
    "AlertRead",
    "UserCreate", "UserRead", "Token", "TokenData",
    "RestockReportItem", "RestockReport",
]
