# 📦 Inventory Management & Stock Alert System

A production-ready inventory management system built with **FastAPI** and **SQLAlchemy**. It tracks stock levels in real time, dispatches automated low-stock alerts via **Email** and **Slack**, and generates professional restock reports in **Excel** and **PDF** formats.

---

## About

Managing inventory manually leads to stockouts, overstocking, and lost revenue. This system automates the entire inventory lifecycle — from tracking every stock movement to alerting your team the moment a product drops below its reorder threshold. It runs as a REST API with a built-in scheduler for periodic checks and a CLI for quick operations.

## Features

- **Real-Time Stock Tracking** — Full CRUD for products with quantity, cost, and location tracking
- **Automated Low-Stock Alerts** — Periodic background checks with configurable thresholds per product
- **Email Notifications** — Styled HTML alerts sent via SMTP with product details and severity levels
- **Slack Integration** — Rich Block Kit notifications pushed to your team's Slack channel
- **Restock Report Generation** — Professional reports exportable as JSON, Excel (.xlsx), and PDF
- **Stock Movement Audit Trail** — Every inbound, outbound, adjustment, and return is logged
- **Supplier & Category Management** — Organize products by category and track supplier lead times
- **JWT Authentication** — Role-based access control (Admin, Manager, Viewer)
- **Background Scheduler** — APScheduler runs periodic stock checks and weekly report generation
- **Interactive CLI** — Seed data, run checks, generate reports, and view status from the terminal

## Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Runtime |
| FastAPI | 0.115.x | REST API framework |
| SQLAlchemy | 2.0.x | Async ORM |
| Alembic | 1.15.x | Database migrations |
| Pydantic | 2.11.x | Data validation |
| APScheduler | 3.11.x | Background job scheduling |
| aiosmtplib | 3.0.x | Async email delivery |
| httpx | 0.28.x | Slack webhook client |
| openpyxl | 3.1.x | Excel report generation |
| ReportLab | 4.4.x | PDF report generation |
| Rich | 14.0.x | CLI formatting |
| pytest | 8.3.x | Testing framework |

## Project Structure

```
Inventory-Management-Stock-Alert-System/
├── app/
│   ├── __init__.py
│   ├── config.py                 # Pydantic settings (env vars)
│   ├── database.py               # Async SQLAlchemy engine & session
│   ├── main.py                   # FastAPI app entry point
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py               # Declarative base & mixins
│   │   ├── product.py            # Product model
│   │   ├── category.py           # Category model
│   │   ├── supplier.py           # Supplier model
│   │   ├── stock_movement.py     # Stock movement audit log
│   │   ├── alert.py              # Alert records
│   │   └── user.py               # User & roles
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── product.py            # Request/response schemas
│   │   ├── category.py
│   │   ├── supplier.py
│   │   ├── stock_movement.py
│   │   ├── alert.py
│   │   ├── user.py
│   │   └── report.py
│   ├── crud/
│   │   ├── __init__.py
│   │   ├── product.py            # Product DB operations
│   │   ├── category.py
│   │   ├── supplier.py
│   │   ├── stock_movement.py
│   │   ├── alert.py
│   │   └── user.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py               # JWT & password hashing
│   │   ├── email_service.py      # SMTP notifications
│   │   ├── slack_service.py      # Slack webhook notifications
│   │   ├── alert_engine.py       # Stock check & alert dispatch
│   │   ├── report_service.py     # Excel & PDF report generation
│   │   └── scheduler.py          # APScheduler background jobs
│   └── routes/
│       ├── __init__.py
│       ├── auth.py               # Register, login, /me
│       ├── products.py           # Product CRUD + low-stock
│       ├── categories.py
│       ├── suppliers.py
│       ├── stock_movements.py    # Record movements
│       ├── alerts.py             # View, resolve, manual check
│       └── reports.py            # Restock reports (JSON/Excel/PDF)
├── tests/
│   ├── __init__.py
│   ├── conftest.py               # Fixtures & test DB setup
│   ├── test_auth.py
│   └── test_inventory.py
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── alembic.ini
├── cli.py                        # Rich CLI interface
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

## Installation

### Prerequisites

- Python 3.11 or higher
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/facingshootingstar/Inventory-Management-Stock-Alert-System.git
cd Inventory-Management-Stock-Alert-System

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your SMTP and Slack credentials

# Initialize the database
python cli.py init

# Seed sample data (optional)
python cli.py seed
```

## How to Use

### Start the API Server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000` with interactive docs at `/docs`.

### CLI Commands

```bash
# Initialize database tables
python cli.py init

# Seed with sample inventory data
python cli.py seed

# View inventory status summary
python cli.py status

# Run a manual stock check & dispatch alerts
python cli.py check

# Generate restock reports (Excel + PDF)
python cli.py report
```

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register a new user |
| POST | `/api/v1/auth/login` | Login & get JWT token |
| GET | `/api/v1/auth/me` | Current user info |
| GET | `/api/v1/products/` | List products (paginated, searchable) |
| POST | `/api/v1/products/` | Create a product |
| GET | `/api/v1/products/low-stock` | List low-stock products |
| GET | `/api/v1/products/{id}` | Get product details |
| PATCH | `/api/v1/products/{id}` | Update a product |
| DELETE | `/api/v1/products/{id}` | Delete a product |
| POST | `/api/v1/stock-movements/` | Record a stock movement |
| GET | `/api/v1/stock-movements/product/{id}` | Movement history |
| GET | `/api/v1/alerts/` | Unresolved alerts |
| POST | `/api/v1/alerts/check-now` | Trigger manual stock check |
| PATCH | `/api/v1/alerts/{id}/resolve` | Resolve an alert |
| GET | `/api/v1/reports/restock` | Restock report (JSON) |
| GET | `/api/v1/reports/restock/excel` | Download Excel report |
| GET | `/api/v1/reports/restock/pdf` | Download PDF report |

### Docker

```bash
docker-compose up --build
```

### Run Tests

```bash
pytest
```

## Screenshots

> Screenshots will be added here showcasing the API documentation, CLI output, and generated reports.

`/docs` — Interactive Swagger UI

`cli.py status` — Terminal inventory summary

`cli.py report` — Rich table + exported reports

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
