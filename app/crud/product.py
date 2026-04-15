"""
Product CRUD operations.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


class ProductCRUD:
    """Database operations for products."""

    @staticmethod
    async def create(db: AsyncSession, data: ProductCreate) -> Product:
        product = Product(**data.model_dump())
        db.add(product)
        await db.flush()
        await db.refresh(product)
        return product

    @staticmethod
    async def get_by_id(db: AsyncSession, product_id: int) -> Product | None:
        result = await db.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_sku(db: AsyncSession, sku: str) -> Product | None:
        result = await db.execute(select(Product).where(Product.sku == sku))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_all(
        db: AsyncSession,
        *,
        page: int = 1,
        per_page: int = 20,
        search: str | None = None,
        category_id: int | None = None,
        low_stock_only: bool = False,
        is_active: bool = True,
    ) -> tuple[list[Product], int]:
        query = select(Product).where(Product.is_active == is_active)

        if search:
            query = query.where(
                Product.name.ilike(f"%{search}%") | Product.sku.ilike(f"%{search}%")
            )
        if category_id:
            query = query.where(Product.category_id == category_id)
        if low_stock_only:
            query = query.where(Product.quantity <= Product.low_stock_threshold)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = (await db.execute(count_query)).scalar() or 0

        # Paginate
        query = query.offset((page - 1) * per_page).limit(per_page)
        result = await db.execute(query)
        products = list(result.scalars().all())

        return products, total

    @staticmethod
    async def update(db: AsyncSession, product: Product, data: ProductUpdate) -> Product:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        await db.flush()
        await db.refresh(product)
        return product

    @staticmethod
    async def delete(db: AsyncSession, product: Product) -> None:
        await db.delete(product)
        await db.flush()

    @staticmethod
    async def get_low_stock_products(db: AsyncSession) -> list[Product]:
        """Return all active products whose quantity is at or below their threshold."""
        result = await db.execute(
            select(Product).where(
                Product.is_active == True,  # noqa: E712
                Product.quantity <= Product.low_stock_threshold,
            )
        )
        return list(result.scalars().all())

    @staticmethod
    async def adjust_quantity(db: AsyncSession, product: Product, delta: int) -> Product:
        """Adjust product quantity by delta (positive = add, negative = subtract)."""
        product.quantity = max(0, product.quantity + delta)
        await db.flush()
        await db.refresh(product)
        return product
