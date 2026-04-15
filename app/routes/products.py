"""
Product routes — full CRUD for inventory items.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.product import ProductCRUD
from app.database import get_db
from app.schemas.product import ProductCreate, ProductListResponse, ProductRead, ProductUpdate
from app.services.auth import get_current_user

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Create a new product."""
    existing = await ProductCRUD.get_by_sku(db, data.sku)
    if existing:
        raise HTTPException(status_code=400, detail=f"Product with SKU '{data.sku}' already exists")
    product = await ProductCRUD.create(db, data)
    return _product_to_read(product)


@router.get("/", response_model=ProductListResponse)
async def list_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = None,
    category_id: int | None = None,
    low_stock_only: bool = False,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """List products with pagination, search, and filtering."""
    products, total = await ProductCRUD.get_all(
        db,
        page=page,
        per_page=per_page,
        search=search,
        category_id=category_id,
        low_stock_only=low_stock_only,
    )
    return ProductListResponse(
        items=[_product_to_read(p) for p in products],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/low-stock", response_model=list[ProductRead])
async def get_low_stock(
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get all products currently below their stock threshold."""
    products = await ProductCRUD.get_low_stock_products(db)
    return [_product_to_read(p) for p in products]


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Get a single product by ID."""
    product = await ProductCRUD.get_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_read(product)


@router.patch("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Update a product."""
    product = await ProductCRUD.get_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product = await ProductCRUD.update(db, product, data)
    return _product_to_read(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    """Delete a product."""
    product = await ProductCRUD.get_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    await ProductCRUD.delete(db, product)


def _product_to_read(product) -> ProductRead:
    """Convert ORM model to read schema with computed fields."""
    return ProductRead(
        id=product.id,
        sku=product.sku,
        name=product.name,
        description=product.description,
        unit_price=product.unit_price,
        cost_price=product.cost_price,
        quantity=product.quantity,
        low_stock_threshold=product.low_stock_threshold,
        reorder_quantity=product.reorder_quantity,
        location=product.location,
        barcode=product.barcode,
        category_id=product.category_id,
        supplier_id=product.supplier_id,
        is_active=product.is_active,
        is_low_stock=product.is_low_stock,
        is_critical_stock=product.is_critical_stock,
        stock_value=product.stock_value,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )
