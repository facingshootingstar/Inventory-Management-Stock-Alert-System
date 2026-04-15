"""
CLI interface for the Inventory Management System.

Provides commands for seeding data, running checks, and generating reports
without starting the full API server.
"""

import asyncio

import click
from rich.console import Console
from rich.table import Table

from app.config import get_settings
from app.database import async_session_factory, init_db
from app.crud.product import ProductCRUD
from app.crud.category import CategoryCRUD
from app.crud.supplier import SupplierCRUD
from app.schemas.category import CategoryCreate
from app.schemas.product import ProductCreate
from app.schemas.supplier import SupplierCreate
from app.services.alert_engine import check_and_alert
from app.services.report_service import (
    export_report_excel,
    export_report_pdf,
    generate_restock_report,
)

console = Console()
settings = get_settings()


def run_async(coro):
    """Helper to run async functions from sync CLI context."""
    return asyncio.get_event_loop().run_until_complete(coro)


@click.group()
def cli():
    """📦 Inventory Management & Stock Alert System — CLI"""
    pass


@cli.command()
def init():
    """Initialize the database (create tables)."""
    run_async(init_db())
    console.print("[bold green]✅ Database initialized successfully.[/bold green]")


@cli.command()
def seed():
    """Seed the database with sample data for testing."""

    async def _seed():
        await init_db()
        async with async_session_factory() as db:
            # Categories
            categories = [
                CategoryCreate(name="Electronics", description="Electronic devices and components"),
                CategoryCreate(name="Office Supplies", description="Paper, pens, and desk accessories"),
                CategoryCreate(name="Hardware", description="Tools, fasteners, and building materials"),
                CategoryCreate(name="Packaging", description="Boxes, tape, and shipping materials"),
            ]
            cat_objs = []
            for cat_data in categories:
                cat = await CategoryCRUD.create(db, cat_data)
                cat_objs.append(cat)

            # Suppliers
            suppliers = [
                SupplierCreate(
                    name="TechSource Inc.",
                    contact_email="orders@techsource.com",
                    contact_phone="+1-555-0101",
                    lead_time_days=5,
                ),
                SupplierCreate(
                    name="OfficeMax Pro",
                    contact_email="bulk@officemaxpro.com",
                    contact_phone="+1-555-0202",
                    lead_time_days=3,
                ),
                SupplierCreate(
                    name="BuildRight Supply",
                    contact_email="sales@buildright.com",
                    contact_phone="+1-555-0303",
                    lead_time_days=7,
                ),
            ]
            sup_objs = []
            for sup_data in suppliers:
                sup = await SupplierCRUD.create(db, sup_data)
                sup_objs.append(sup)

            # Products (mix of healthy and low-stock)
            products = [
                ProductCreate(
                    sku="ELEC-001", name="USB-C Cable 2m", quantity=150,
                    unit_price=12.99, cost_price=4.50, low_stock_threshold=20,
                    reorder_quantity=100, category_id=cat_objs[0].id, supplier_id=sup_objs[0].id,
                ),
                ProductCreate(
                    sku="ELEC-002", name="Wireless Mouse", quantity=8,
                    unit_price=29.99, cost_price=12.00, low_stock_threshold=15,
                    reorder_quantity=50, category_id=cat_objs[0].id, supplier_id=sup_objs[0].id,
                ),
                ProductCreate(
                    sku="ELEC-003", name="HDMI Adapter", quantity=2,
                    unit_price=19.99, cost_price=7.00, low_stock_threshold=10,
                    reorder_quantity=40, category_id=cat_objs[0].id, supplier_id=sup_objs[0].id,
                ),
                ProductCreate(
                    sku="OFFC-001", name="A4 Copy Paper (Ream)", quantity=45,
                    unit_price=8.99, cost_price=3.50, low_stock_threshold=20,
                    reorder_quantity=200, category_id=cat_objs[1].id, supplier_id=sup_objs[1].id,
                ),
                ProductCreate(
                    sku="OFFC-002", name="Ballpoint Pen (Box of 50)", quantity=5,
                    unit_price=14.99, cost_price=5.00, low_stock_threshold=10,
                    reorder_quantity=30, category_id=cat_objs[1].id, supplier_id=sup_objs[1].id,
                ),
                ProductCreate(
                    sku="OFFC-003", name="Sticky Notes (Pack of 12)", quantity=0,
                    unit_price=6.99, cost_price=2.50, low_stock_threshold=8,
                    reorder_quantity=50, category_id=cat_objs[1].id, supplier_id=sup_objs[1].id,
                ),
                ProductCreate(
                    sku="HDWR-001", name='Hex Bolt M8x40 (100pc)', quantity=500,
                    unit_price=24.99, cost_price=10.00, low_stock_threshold=50,
                    reorder_quantity=500, category_id=cat_objs[2].id, supplier_id=sup_objs[2].id,
                ),
                ProductCreate(
                    sku="HDWR-002", name="Cable Ties (1000pc)", quantity=3,
                    unit_price=15.99, cost_price=5.50, low_stock_threshold=10,
                    reorder_quantity=100, category_id=cat_objs[2].id, supplier_id=sup_objs[2].id,
                ),
                ProductCreate(
                    sku="PACK-001", name="Shipping Box 30x20x15cm", quantity=200,
                    unit_price=1.99, cost_price=0.75, low_stock_threshold=50,
                    reorder_quantity=500, category_id=cat_objs[3].id, supplier_id=sup_objs[2].id,
                ),
                ProductCreate(
                    sku="PACK-002", name="Bubble Wrap Roll 50m", quantity=7,
                    unit_price=22.99, cost_price=9.00, low_stock_threshold=10,
                    reorder_quantity=20, category_id=cat_objs[3].id, supplier_id=sup_objs[2].id,
                ),
            ]
            for prod_data in products:
                await ProductCRUD.create(db, prod_data)

            await db.commit()
            console.print(f"[bold green]✅ Seeded {len(categories)} categories, "
                          f"{len(suppliers)} suppliers, {len(products)} products.[/bold green]")

    run_async(_seed())


@cli.command()
def check():
    """Run a manual stock-level check and dispatch alerts."""

    async def _check():
        await init_db()
        async with async_session_factory() as db:
            result = await check_and_alert(db)
            await db.commit()
            console.print(f"[bold cyan]📋 Check result:[/bold cyan] {result}")

    run_async(_check())


@cli.command()
def report():
    """Generate a restock report (JSON, Excel, PDF)."""

    async def _report():
        await init_db()
        async with async_session_factory() as db:
            rep = await generate_restock_report(db)

            if rep.total_items == 0:
                console.print("[bold green]✅ All stock levels are healthy — no report needed.[/bold green]")
                return

            # Display in terminal
            table = Table(title="📦 Restock Report", show_lines=True)
            table.add_column("SKU", style="cyan")
            table.add_column("Product", style="white")
            table.add_column("Qty", style="red", justify="right")
            table.add_column("Threshold", justify="right")
            table.add_column("Reorder", justify="right")
            table.add_column("Supplier", style="yellow")
            table.add_column("Est. Cost", style="green", justify="right")

            for item in rep.items:
                table.add_row(
                    item.sku,
                    item.name,
                    str(item.current_quantity),
                    str(item.low_stock_threshold),
                    str(item.reorder_quantity),
                    item.supplier_name or "N/A",
                    f"${item.estimated_cost:,.2f}",
                )

            console.print(table)
            console.print(
                f"\n[bold]Total estimated restock cost:[/bold] "
                f"[green]${rep.total_estimated_cost:,.2f}[/green]"
            )

            # Export files
            excel_path = export_report_excel(rep)
            pdf_path = export_report_pdf(rep)
            console.print(f"\n[dim]Excel:[/dim] {excel_path}")
            console.print(f"[dim]PDF:[/dim]   {pdf_path}")

    run_async(_report())


@cli.command()
def status():
    """Show inventory status summary."""

    async def _status():
        await init_db()
        async with async_session_factory() as db:
            all_products, total = await ProductCRUD.get_all(db, per_page=1000)
            low_stock = await ProductCRUD.get_low_stock_products(db)

            console.print(f"\n[bold]📊 Inventory Summary[/bold]")
            console.print(f"  Total products:    [cyan]{total}[/cyan]")
            console.print(f"  Low stock items:   [yellow]{len(low_stock)}[/yellow]")

            critical = [p for p in low_stock if p.is_critical_stock]
            console.print(f"  Critical items:    [red]{len(critical)}[/red]")

            total_value = sum(p.stock_value for p in all_products)
            console.print(f"  Total stock value: [green]${total_value:,.2f}[/green]\n")

            if low_stock:
                table = Table(title="⚠️  Low Stock Items")
                table.add_column("SKU", style="cyan")
                table.add_column("Product")
                table.add_column("Qty", style="red", justify="right")
                table.add_column("Threshold", justify="right")
                for p in low_stock:
                    emoji = "🔴" if p.is_critical_stock else "🟡"
                    table.add_row(p.sku, f"{emoji} {p.name}", str(p.quantity), str(p.low_stock_threshold))
                console.print(table)

    run_async(_status())


if __name__ == "__main__":
    cli()
