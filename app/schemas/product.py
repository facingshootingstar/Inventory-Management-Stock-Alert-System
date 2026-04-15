"""
Product schemas.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    sku: str = Field(..., min_length=1, max_length=50)
    description: str | None = None
    unit_price: float = Field(ge=0, default=0.0)
    cost_price: float = Field(ge=0, default=0.0)
    low_stock_threshold: int = Field(ge=0, default=10)
    reorder_quantity: int = Field(ge=1, default=50)
    location: str | None = None
    barcode: str | None = None
    category_id: int | None = None
    supplier_id: int | None = None


class ProductCreate(ProductBase):
    quantity: int = Field(ge=0, default=0)


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    unit_price: float | None = Field(None, ge=0)
    cost_price: float | None = Field(None, ge=0)
    low_stock_threshold: int | None = Field(None, ge=0)
    reorder_quantity: int | None = Field(None, ge=1)
    location: str | None = None
    barcode: str | None = None
    category_id: int | None = None
    supplier_id: int | None = None
    is_active: bool | None = None


class ProductRead(ProductBase):
    id: int
    quantity: int
    is_active: bool
    is_low_stock: bool = False
    is_critical_stock: bool = False
    stock_value: float = 0.0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    per_page: int
