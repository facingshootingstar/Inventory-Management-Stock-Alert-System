"""
Report schemas.
"""

from datetime import datetime

from pydantic import BaseModel


class RestockReportItem(BaseModel):
    product_id: int
    sku: str
    name: str
    current_quantity: int
    low_stock_threshold: int
    reorder_quantity: int
    supplier_name: str | None
    supplier_email: str | None
    estimated_cost: float


class RestockReport(BaseModel):
    generated_at: datetime
    total_items: int
    total_estimated_cost: float
    items: list[RestockReportItem]
