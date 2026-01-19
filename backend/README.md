# Operational ERP Backend - Production Grade

A complete operational ERP system for food manufacturing, built with Django REST Framework and PostgreSQL.

## 🎯 System Overview

This is **NOT a tutorial app** - it's a production-grade ERP system inspired by Odoo SaaS architecture, handling:

- ✅ Product Master Management (Raw Materials + Finished Goods)
- ✅ Raw Material Receipts with Batch Tracking
- ✅ Real-time Inventory Management (FEFO - First Expiry, First Out)
- ✅ Production Orders with State Machine
- ✅ Raw Material Consumption Tracking
- ✅ Finished Goods with Automatic Batch Generation
- ✅ Quality Control with Immutable Records
- ✅ Role-Based Access Control
- ✅ Complete Audit Trail
- ✅ Transaction-Safe Operations

---

## 🏗️ Architecture Decisions

### Why Django REST Framework?

**Chosen over FastAPI because:**

1. **Mature ORM** - Complex business relationships (Product → Inventory → Production → QC)
2. **Built-in Transaction Management** - Critical for ERP (all-or-nothing operations)
3. **Django Admin** - Operational oversight and data inspection
4. **Battle-tested Audit Logging** - django-simple-history for immutable audit trail
5. **Object-level Permissions** - django-guardian for granular access control
6. **Similar to Odoo** - Uses ORM patterns like Odoo (Python-based ERP)
7. **Monolithic ERP Architecture** - Better for stateful business logic than microservices

**FastAPI is excellent for:**
- High-performance microservices
- Async operations
- API-first architectures

**But ERP systems need:**
- Complex transactional integrity
- Rich ORM with relationships
- Mature ecosystem for business logic
- Built-in admin interface

---

## 📊 Database Schema

### Core Models

```
User (Extended Django User)
├── Role-based access (STORE_USER, PRODUCTION_USER, QC_USER, MANAGER, ADMIN)
├── Employee ID
└── Permission methods

AuditLog
├── Tracks all critical operations
├── WHO did WHAT, WHEN, and WHY
└── Immutable records
```

### Product Management (Section 1)

```
Product (Master Data)
├── id (UUID)
├── name (unique)
├── product_type (RAW_MATERIAL | FINISHED_GOOD)
├── unit_of_measure (kg, liter, packet, unit)
├── shelf_life_days
├── storage_type (NORMAL | COLD_STORAGE)
├── minimum_stock_level
└── Methods:
    ├── calculate_expiry_date()
    ├── get_current_stock()
    └── can_delete()
```

### Inventory Management (Sections 2-3)

```
RawMaterialReceipt (Goods Receipt)
├── supplier_name
├── product_id → Product (RAW_MATERIAL only)
├── batch_number (unique per product)
├── expiry_date (must be future)
├── quantity_received
├── storage_location
└── On Save: Auto-creates InventoryStock

InventoryStock (Real-time)
├── product_id → Product
├── batch_number (unique per product)
├── expiry_date
├── available_quantity (≥0, enforced by DB constraint)
├── reserved_quantity (≥0, enforced by DB constraint)
├── storage_location
├── status (AVAILABLE | RESERVED | BLOCKED | EXPIRED)
└── Methods:
    ├── reserve_quantity() - Transaction-safe
    ├── consume_quantity() - Transaction-safe
    └── release_reservation() - Transaction-safe
```

### Production Management (Sections 4-6)

```
ProductionOrder (Manufacturing)
├── order_number (auto-generated: MO-YYYYMMDD-XXXX)
├── product_id → Product (FINISHED_GOOD only)
├── planned_quantity
├── actual_quantity
├── status (DRAFT → CONFIRMED → IN_PROGRESS → COMPLETED | CANCELLED)
├── State Machine:
    ├── can_start() - Validates raw material availability
    ├── start_production() - Reserves materials (FEFO)
    ├── complete_production() - Consumes materials, creates finished goods
    └── cancel_production() - Releases reserved materials

ProductionConsumption (BOM Lines)
├── production_order_id
├── raw_material_product_id
├── planned_quantity
├── actual_quantity
├── wastage_quantity
└── Full traceability

FinishedGoodsBatch (Output)
├── product_id
├── batch_number (auto-generated: FG-YYYYMMDD-XXXX)
├── expiry_date (auto-calculated)
├── quantity_produced
├── available_quantity (0 until QC PASS)
├── production_order_id (traceability)
├── qc_status (PENDING | PASS | FAIL)
└── Methods:
    ├── pass_qc() - Makes inventory available
    ├── fail_qc() - Blocks inventory
    └── get_traceability_info()
```

### Quality Management (Section 7)

```
QualityCheck (Immutable)
├── finished_goods_batch_id
├── qc_result (PASS | FAIL)
├── remarks
├── checked_by (QC_USER only)
├── checked_at
└── IMMUTABLE: Cannot update or delete after creation
```

---

## 🔐 Role-Based Access Control (Section 8)

### User Roles & Permissions

| Role | Permissions |
|------|-------------|
| **STORE_USER** | Create receipts, manage inventory, view all |
| **PRODUCTION_USER** | Manage production orders, view inventory, view all |
| **QC_USER** | Perform quality checks, view all |
| **MANAGER** | Read-only access to everything |
| **ADMIN** | Full access, can make corrections |

### Permission Enforcement

1. **Model Level** - Validation in `clean()` methods
2. **API Level** - Permission classes in ViewSets
3. **Database Level** - Check constraints for data integrity

---

## 🛡️ Data Integrity & Audit (Section 9)

### Transaction Safety

All critical operations use `@transaction.atomic`:
- Raw material receipt → inventory update
- Production start → reserve materials
- Production complete → consume materials → create finished goods → QC
- QC pass/fail → update finished goods availability

**If ANY step fails, ENTIRE transaction rolls back**

### Audit Trail

1. **Simple History** - Automatic model history tracking
2. **AuditLog Model** - Custom audit for business operations
3. **log_audit()** - Helper function called on critical operations

### Soft Deletes

- No hard deletes (referential integrity preserved)
- `is_deleted` flag + `deleted_at` timestamp
- Deleted records excluded from queries but retained for audit

---

## 🚀 Setup Instructions

### Prerequisites

```bash
- Python 3.10+
- PostgreSQL 13+
- Redis (for Celery background tasks)
```

### 1. Create Python Virtual Environment

```bash
cd backend
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Database

Create PostgreSQL database:

```sql
CREATE DATABASE operational_erp;
CREATE USER erp_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE operational_erp TO erp_user;
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and update:

```bash
DB_NAME=operational_erp
DB_USER=erp_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

REDIS_URL=redis://localhost:6379/0
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit: **http://localhost:8000/admin/**

### 8. Start Celery (Background Tasks)

In separate terminal:

```bash
# Worker
celery -A config worker -l info

# Beat (scheduler)
celery -A config beat -l info
```

---

## 📡 API Endpoints

### Authentication

```http
POST /api/auth/token/          # Get JWT token
POST /api/auth/token/refresh/  # Refresh token
```

### Products

```http
GET    /api/products/products/              # List all products
POST   /api/products/products/              # Create product
GET    /api/products/products/{id}/         # Get product detail
PUT    /api/products/products/{id}/         # Update product
DELETE /api/products/products/{id}/         # Soft delete product

GET /api/products/products/low_stock/       # Get low stock products
GET /api/products/products/raw_materials/   # Get all raw materials
GET /api/products/products/finished_goods/  # Get all finished goods
GET /api/products/products/{id}/stock_info/ # Get stock info
```

### Inventory

```http
GET  /api/inventory/receipts/                      # List receipts
POST /api/inventory/receipts/                      # Create receipt
GET  /api/inventory/receipts/{id}/                 # Get receipt detail

GET /api/inventory/receipts/expiring_soon/         # Get expiring receipts
GET /api/inventory/receipts/by_supplier/?supplier= # Filter by supplier

GET  /api/inventory/stock/                         # List inventory stock
GET  /api/inventory/stock/{id}/                    # Get stock detail

GET  /api/inventory/stock/available/               # Get available stock
GET  /api/inventory/stock/expired/                 # Get expired stock
GET  /api/inventory/stock/expiring_soon/?days=30   # Get expiring soon
GET  /api/inventory/stock/stock_summary/           # Stock summary by product

POST /api/inventory/stock/{id}/reserve/            # Reserve stock
POST /api/inventory/stock/{id}/release/            # Release reservation
```

### Production

```http
GET  /api/production/orders/              # List production orders
POST /api/production/orders/              # Create production order
GET  /api/production/orders/{id}/         # Get order detail
PUT  /api/production/orders/{id}/         # Update order

POST /api/production/orders/{id}/start/    # Start production
POST /api/production/orders/{id}/complete/ # Complete production
POST /api/production/orders/{id}/cancel/   # Cancel production

GET /api/production/orders/in_progress/    # Get orders in progress
GET /api/production/orders/{id}/check_materials/ # Check material availability

GET /api/production/finished-goods/        # List finished goods batches
GET /api/production/finished-goods/{id}/   # Get batch detail
GET /api/production/finished-goods/{id}/traceability/ # Get traceability
```

### Quality

```http
GET  /api/quality/checks/           # List QC records
POST /api/quality/checks/           # Create QC record
GET  /api/quality/checks/{id}/      # Get QC detail

GET /api/quality/checks/pending/    # Get batches pending QC
GET /api/quality/checks/pass_rate/?days=30  # QC pass rate statistics
GET /api/quality/checks/by_product/ # QC stats by product
```

---

## 📝 API Usage Examples

### 1. Create Product

```bash
curl -X POST http://localhost:8000/api/products/products/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wheat Flour Premium",
    "product_type": "RAW_MATERIAL",
    "category": "Flour",
    "unit_of_measure": "kg",
    "shelf_life_days": 365,
    "storage_type": "NORMAL",
    "minimum_stock_level": 100
  }'
```

### 2. Create Raw Material Receipt

```bash
curl -X POST http://localhost:8000/api/inventory/receipts/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_name": "ABC Suppliers",
    "product": "PRODUCT_UUID",
    "batch_number": "BATCH-2026-001",
    "expiry_date": "2027-01-18",
    "quantity_received": 500,
    "storage_location": "Warehouse-A-Rack-5",
    "received_date": "2026-01-18"
  }'
```

### 3. Create Production Order

```bash
curl -X POST http://localhost:8000/api/production/orders/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product": "FINISHED_GOOD_UUID",
    "planned_quantity": 100,
    "production_date": "2026-01-20",
    "raw_material_consumptions": [
      {
        "raw_material_product": "RAW_MATERIAL_UUID",
        "planned_quantity": 50
      }
    ]
  }'
```

### 4. Start Production

```bash
curl -X POST http://localhost:8000/api/production/orders/{id}/start/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. Complete Production

```bash
curl -X POST http://localhost:8000/api/production/orders/{id}/complete/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "actual_quantity": 98
  }'
```

### 6. Perform Quality Check

```bash
curl -X POST http://localhost:8000/api/quality/checks/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "finished_goods_batch": "BATCH_UUID",
    "qc_result": "PASS",
    "remarks": "All parameters within specification",
    "visual_inspection": true,
    "weight_check": true,
    "packaging_check": true
  }'
```

---

## 🧪 Background Tasks (Celery)

### Configured Tasks

1. **check_expired_inventory** - Runs daily at midnight
   - Flags expired inventory batches
   - Updates status to EXPIRED

2. **check_low_stock** - Runs every 6 hours
   - Identifies products below minimum stock level
   - Logs alert (can be extended to send notifications)

3. **check_expiring_soon** - Manual/scheduled
   - Identifies batches expiring within N days
   - Returns list for proactive action

---

## 🎯 Key Features

### 1. Transaction Safety

```python
@transaction.atomic
def complete_production(self, actual_quantity, user):
    # If ANY step fails, ENTIRE transaction rolls back
    # 1. Consume raw materials
    # 2. Create finished goods batch
    # 3. Update production order status
```

### 2. FEFO (First Expiry, First Out)

```python
# Always consume materials expiring first
available_batches = InventoryStock.objects.filter(
    ...
).order_by('expiry_date')  # FEFO principle
```

### 3. State Machine for Production

```
DRAFT → CONFIRMED → IN_PROGRESS → COMPLETED
   ↓                       ↓
CANCELLED ←────────────────┘
```

### 4. Immutable QC Records

```python
def save(self, *args, **kwargs):
    if self.pk:
        raise ValidationError("Quality check records cannot be modified")
```

### 5. Full Traceability

```python
finished_batch.get_traceability_info()
# Returns: Production order → Raw material batches → Quantities
```

---

## 🔍 Database Constraints

### Check Constraints

```sql
-- No negative stock
CHECK (available_quantity >= 0)
CHECK (reserved_quantity >= 0)
```

### Unique Constraints

```sql
-- Unique batch per product
UNIQUE (product, batch_number) WHERE is_deleted = FALSE
```

### Foreign Key Protection

```sql
-- ON DELETE PROTECT (cannot delete if referenced)
product_id → Product (PROTECT)
production_order_id → ProductionOrder (PROTECT)
```

---

## 📈 Testing & Validation

### Run Tests

```bash
python manage.py test
```

### Check Migrations

```bash
python manage.py makemigrations --check --dry-run
```

### Validate Models

```bash
python manage.py check
```

---

## 🚧 Phase 2 Complete - Ready for Phase 3

### What's Built:
✅ All 10 sections implemented
✅ Transaction-safe operations
✅ Role-based access control
✅ Complete audit trail
✅ Background tasks
✅ REST APIs with filtering/search
✅ Django admin interface

### Next (Phase 3):
- Advanced workflows (approval chains)
- Notifications & alerts
- Report generation
- Integration APIs

### Next (Phase 4):
- Dashboard frontend integration
- Real-time updates (WebSockets)
- Advanced analytics

---

## 📚 Code Quality

- ✅ Comprehensive docstrings
- ✅ Inline comments explaining business logic
- ✅ Type hints where applicable
- ✅ Validation at multiple levels
- ✅ Error handling with meaningful messages
- ✅ Logging for operations
- ✅ No placeholder logic
- ✅ Production-grade code

---

**This is ERP-grade logic, not a CRUD app.**

Designed to handle real operational complexity with data integrity, audit trails, and transaction safety at the core.
