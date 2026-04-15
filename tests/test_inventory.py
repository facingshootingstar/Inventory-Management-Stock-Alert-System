"""
Tests for product and inventory endpoints.
"""

import pytest
from httpx import AsyncClient


async def _register_and_login(client: AsyncClient) -> dict:
    """Helper: register a user and return auth headers."""
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": "inventory_user",
            "email": "inv@example.com",
            "password": "securepassword123",
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "inventory_user", "password": "securepassword123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
    """Test creating a product."""
    headers = await _register_and_login(client)
    response = await client.post(
        "/api/v1/products/",
        json={
            "sku": "TEST-001",
            "name": "Test Widget",
            "quantity": 100,
            "unit_price": 9.99,
            "cost_price": 4.50,
            "low_stock_threshold": 10,
            "reorder_quantity": 50,
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "TEST-001"
    assert data["quantity"] == 100
    assert data["is_low_stock"] is False


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient):
    """Test listing products with pagination."""
    headers = await _register_and_login(client)
    # Create two products
    for i in range(2):
        await client.post(
            "/api/v1/products/",
            json={
                "sku": f"LIST-{i:03d}",
                "name": f"List Item {i}",
                "quantity": 50,
                "unit_price": 5.0,
                "cost_price": 2.0,
            },
            headers=headers,
        )

    response = await client.get("/api/v1/products/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_low_stock_detection(client: AsyncClient):
    """Test that low-stock products are flagged correctly."""
    headers = await _register_and_login(client)
    await client.post(
        "/api/v1/products/",
        json={
            "sku": "LOW-001",
            "name": "Low Stock Item",
            "quantity": 3,
            "unit_price": 10.0,
            "cost_price": 5.0,
            "low_stock_threshold": 10,
        },
        headers=headers,
    )

    response = await client.get("/api/v1/products/low-stock", headers=headers)
    assert response.status_code == 200
    items = response.json()
    assert len(items) >= 1
    assert items[0]["is_low_stock"] is True
    assert items[0]["is_critical_stock"] is True


@pytest.mark.asyncio
async def test_stock_movement_inbound(client: AsyncClient):
    """Test stock inbound movement increases quantity."""
    headers = await _register_and_login(client)
    # Create product
    create_resp = await client.post(
        "/api/v1/products/",
        json={
            "sku": "MOV-001",
            "name": "Movement Test",
            "quantity": 10,
            "unit_price": 5.0,
            "cost_price": 2.0,
        },
        headers=headers,
    )
    product_id = create_resp.json()["id"]

    # Add inbound movement
    resp = await client.post(
        "/api/v1/stock-movements/",
        json={
            "product_id": product_id,
            "movement_type": "inbound",
            "quantity": 25,
            "reference": "PO-12345",
        },
        headers=headers,
    )
    assert resp.status_code == 201

    # Check updated quantity
    product_resp = await client.get(f"/api/v1/products/{product_id}", headers=headers)
    assert product_resp.json()["quantity"] == 35


@pytest.mark.asyncio
async def test_stock_movement_outbound_insufficient(client: AsyncClient):
    """Test that outbound movement with insufficient stock is rejected."""
    headers = await _register_and_login(client)
    create_resp = await client.post(
        "/api/v1/products/",
        json={
            "sku": "OOS-001",
            "name": "Out-of-Stock Test",
            "quantity": 5,
            "unit_price": 10.0,
            "cost_price": 4.0,
        },
        headers=headers,
    )
    product_id = create_resp.json()["id"]

    resp = await client.post(
        "/api/v1/stock-movements/",
        json={
            "product_id": product_id,
            "movement_type": "outbound",
            "quantity": 10,
        },
        headers=headers,
    )
    assert resp.status_code == 400
    assert "Insufficient stock" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_trigger_alert_check(client: AsyncClient):
    """Test manual alert check endpoint."""
    headers = await _register_and_login(client)
    # Create a low-stock product
    await client.post(
        "/api/v1/products/",
        json={
            "sku": "ALERT-001",
            "name": "Alert Test Item",
            "quantity": 2,
            "unit_price": 15.0,
            "cost_price": 6.0,
            "low_stock_threshold": 10,
        },
        headers=headers,
    )

    resp = await client.post("/api/v1/alerts/check-now", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["checked"] is True
    assert data["alerts_created"] >= 1


@pytest.mark.asyncio
async def test_restock_report(client: AsyncClient):
    """Test restock report generation."""
    headers = await _register_and_login(client)
    await client.post(
        "/api/v1/products/",
        json={
            "sku": "RPT-001",
            "name": "Report Test Item",
            "quantity": 1,
            "unit_price": 20.0,
            "cost_price": 8.0,
            "low_stock_threshold": 10,
            "reorder_quantity": 50,
        },
        headers=headers,
    )

    resp = await client.get("/api/v1/reports/restock", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_items"] >= 1
    assert data["total_estimated_cost"] > 0
