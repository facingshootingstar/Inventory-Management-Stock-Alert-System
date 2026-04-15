"""
CRUD operations package.
"""

from app.crud.product import ProductCRUD
from app.crud.category import CategoryCRUD
from app.crud.supplier import SupplierCRUD
from app.crud.stock_movement import StockMovementCRUD
from app.crud.alert import AlertCRUD
from app.crud.user import UserCRUD

__all__ = [
    "ProductCRUD",
    "CategoryCRUD",
    "SupplierCRUD",
    "StockMovementCRUD",
    "AlertCRUD",
    "UserCRUD",
]
