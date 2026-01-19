# 🏭 Production ERP - Complete Architecture

## 📋 System Overview

**Company**: V H Agro Foods Pvt Ltd (Food Manufacturing)  
**Products**: Frozen Baby Corn, Sweet Corn, French Fries, Spring Rolls, Samosas, Mixed Vegetables  
**Technology**: FastAPI + PostgreSQL + React  
**Status**: Production-Ready

---

## 🎯 Core Principles

### What This ERP Does
✅ **Operations Only** - Inventory, Production, Quality, Dispatch  
✅ **Batch-driven** - Complete traceability  
✅ **Expiry-driven** - FEFO logic  
✅ **Transaction-safe** - No data loss  
✅ **Audit-ready** - Immutable ledgers  
✅ **Tally Integration** - Async, retry-safe  

### What This ERP Does NOT Do
❌ GST calculation (Tally handles this)  
❌ Accounting logic (Tally handles this)  
❌ Payroll (Out of scope)  
❌ HR management (Out of scope)  
❌ CRM (Out of scope)  

---

## 🏗️ Backend Architecture

### Technology Stack
```
FastAPI 0.109.0
PostgreSQL 15+
SQLAlchemy 2.0 (ORM)
Alembic (Migrations)
Celery (Background tasks)
Redis (Task queue)
JWT (Authentication)
```

### Project Structure
```
erp-backend/
├── app/
│   ├── core/
│   │   ├── config.py          # Settings (environment-based)
│   │   ├── database.py        # DB connection pooling
│   │   └── security.py        # JWT auth, RBAC
│   ├── models/
│   │   ├── base.py            # Base model (audit fields)
│   │   ├── user.py            # User & roles
│   │   ├── product.py         # Product master
│   │   ├── inventory.py       # Stock, receipts, ledger
│   │   ├── production.py      # Production orders
│   │   ├── quality.py         # QC checks
│   │   ├── dispatch.py        # Dispatch orders
│   │   └── tally.py           # Tally sync queue
│   ├── schemas/               # Pydantic models (validation)
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/     # API routes
│   │       │   ├── auth.py
│   │       │   ├── products.py
│   │       │   ├── inventory.py
│   │       │   ├── production.py
│   │       │   ├── quality.py
│   │       │   ├── dispatch.py
│   │       │   └── reports.py
│   │       └── api.py         # Router aggregator
│   ├── services/              # Business logic
│   │   ├── inventory_service.py
│   │   ├── production_service.py
│   │   └── tally_service.py
│   └── tasks/                 # Celery tasks
│       └── tally_tasks.py
├── alembic/                   # Database migrations
├── tests/                     # Unit & integration tests
├── logs/                      # Application logs
├── main.py                    # FastAPI app entry
└── requirements.txt
```

---

## 📊 Database Models

### Core Entities

#### 1. User (Authentication)
```python
- id: UUID
- username: String (unique)
- email: String (unique)
- hashed_password: String
- role: Enum (STORE_USER, PRODUCTION_USER, QC_USER, MANAGER, ADMIN)
- is_active: Boolean
```

#### 2. Product (Master Data)
```python
- id: UUID
- name: String
- code: String (unique)
- product_type: Enum (RAW_MATERIAL, FINISHED_GOOD)
- category_id: UUID (FK)
- unit_of_measure: Enum (kg, liter, packet, unit)
- shelf_life_days: Integer
- storage_type: Enum (NORMAL, COLD_STORAGE)
```

#### 3. InventoryStock (Real-time Stock)
```python
- id: UUID
- product_id: UUID (FK)
- batch_number: String
- available_quantity: Decimal
- reserved_quantity: Decimal
- expiry_date: Date
- status: Enum (AVAILABLE, RESERVED, EXPIRED, BLOCKED)

Constraints:
- available_quantity >= 0
- reserved_quantity >= 0
- Unique (product_id, batch_number)
- Indexed on expiry_date, status
```

#### 4. StockMovementLedger (Audit Trail - IMMUTABLE)
```python
- id: UUID
- product_id: UUID (FK)
- batch_number: String
- movement_type: Enum (RECEIPT, CONSUMPTION, OUTPUT, DISPATCH)
- quantity: Decimal (positive = IN, negative = OUT)
- reference_type: String
- reference_id: UUID
- movement_date: DateTime
- performed_by_id: UUID (FK to User)

Rules:
- NEVER updated or deleted
- Complete audit trail
```

#### 5. ProductionOrder
```python
- id: UUID
- order_number: String (unique)
- product_id: UUID (FK to finished good)
- planned_quantity: Decimal
- actual_quantity: Decimal
- wastage_quantity: Decimal
- status: Enum (DRAFT, IN_PROGRESS, COMPLETED)
```

#### 6. FinishedGoodsBatch
```python
- id: UUID
- product_id: UUID (FK)
- batch_number: String (unique)
- quantity_produced: Decimal
- production_order_id: UUID (FK)
- qc_status: Enum (PENDING, PASS, FAIL)
- expiry_date: Date
```

#### 7. QualityCheck (IMMUTABLE)
```python
- id: UUID
- product_id: UUID (FK)
- batch_number: String
- qc_result: Enum (PASS, FAIL)
- remarks: String (mandatory)
- checked_by_id: UUID (FK)
- checked_at: DateTime

Rules:
- Never updated/deleted (audit compliance)
```

#### 8. DispatchOrder
```python
- id: UUID
- dispatch_number: String (unique)
- customer_name: String
- dispatch_date: Date
- status: Enum (DRAFT, APPROVED, DISPATCHED)
- approved_by_id: UUID (FK)
```

#### 9. TallySyncQueue (Async Integration)
```python
- id: UUID
- event_type: Enum (PURCHASE, SALES, STOCK_JOURNAL)
- erp_reference_id: UUID
- payload: Text (JSON/XML)
- status: Enum (PENDING, SUCCESS, FAILED)
- retry_count: Integer
- error_message: Text

Rules:
- ERP never waits for Tally
- Auto-retry with exponential backoff
- Manual retry available
```

---

## 🔐 Security & Authentication

### JWT Authentication
```python
POST /api/v1/auth/login
{
  "username": "admin",
  "password": "admin123"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "username": "admin",
    "role": "ADMIN"
  }
}
```

### Role-Based Access Control (RBAC)

| Role | Permissions |
|------|-------------|
| **STORE_USER** | Create raw material receipts, view inventory |
| **PRODUCTION_USER** | Create/complete production orders |
| **QC_USER** | Perform quality checks |
| **MANAGER** | Approve dispatches, view all reports |
| **ADMIN** | Full system access, configure settings |

---

## 🔄 Critical Workflows

### 1. Raw Material Receipt
```
User: STORE_USER
Flow:
1. Receive material from supplier
2. Create RawMaterialReceipt
   - Supplier name
   - Product
   - Batch number
   - Quantity
   - Expiry date
3. System creates InventoryStock record
4. System logs StockMovementLedger (RECEIPT)
5. System pushes TallySyncQueue (PURCHASE event)

Transaction: ACID guaranteed
Tally: Async, non-blocking
```

### 2. Production Order
```
User: PRODUCTION_USER
Flow:
1. Create ProductionOrder (DRAFT)
2. Select finished product
3. Enter planned quantity
4. System checks raw material availability
5. Start production (IN_PROGRESS)
6. System reserves raw material stock
7. Complete production:
   - Enter actual output
   - Enter wastage
   - System deducts raw materials (batch-wise)
   - System creates FinishedGoodsBatch (QC = PENDING)
8. System logs StockMovementLedger

No Tally event (internal operation)
```

### 3. Quality Check (Gate)
```
User: QC_USER
Flow:
1. List FinishedGoodsBatch where qc_status = PENDING
2. Perform QC inspection
3. Enter result (PASS / FAIL)
4. Enter remarks (mandatory)
5. If PASS:
   - Batch becomes AVAILABLE
   - Create InventoryStock record
6. If FAIL:
   - Batch status = BLOCKED
   - Cannot be dispatched

QC history: IMMUTABLE
```

### 4. Dispatch Order (FEFO)
```
User: MANAGER
Flow:
1. Create DispatchOrder (DRAFT)
2. Select customer
3. Add products
4. System suggests batches (FEFO - First Expiry First Out)
5. Select batches
6. Manager approves (APPROVED)
7. Dispatch (DISPATCHED):
   - Reduce InventoryStock
   - Log StockMovementLedger (DISPATCH)
   - Push TallySyncQueue (SALES event)

Transaction: ACID guaranteed
Tally: Async, non-blocking
```

---

## 🔄 Tally Integration (Critical Design)

### Principles
✅ **Async**: ERP never waits for Tally  
✅ **Non-blocking**: Operations continue if Tally is down  
✅ **Retry-safe**: Automatic retry with exponential backoff  
✅ **Idempotent**: Safe to retry failed syncs  
✅ **Manual retry**: Admin can trigger manual sync  

### Implementation
```python
# On raw material receipt
1. Create RawMaterialReceipt (commit to DB)
2. Push to TallySyncQueue (separate transaction)
3. Return success to user immediately
4. Background worker processes queue:
   - Retry 3 times (5 min delay)
   - If still failing, mark FAILED
   - Admin alerted
   - Admin can manually retry

# Celery Task (Background)
@celery.task
def process_tally_sync():
    pending = TallySyncQueue.filter(status=PENDING)
    for sync in pending:
        try:
            response = send_to_tally(sync.payload)
            sync.mark_success(response.voucher_number)
        except Exception as e:
            sync.mark_failed(str(e))
            if sync.can_retry():
                schedule_retry(sync)
```

---

## 📊 API Endpoints (/api/v1)

### Authentication
```
POST /auth/login                  # Login (get JWT)
POST /auth/refresh                # Refresh token
GET  /auth/me                     # Current user info
```

### Products
```
GET    /products                  # List products
POST   /products                  # Create product (ADMIN)
GET    /products/{id}             # Get product
PUT    /products/{id}             # Update product (ADMIN)
DELETE /products/{id}             # Soft delete (ADMIN)
```

### Inventory
```
GET  /inventory/stock             # List stock (with filters)
POST /inventory/receipts          # Create receipt (STORE_USER)
GET  /inventory/stock/available   # Available stock only
GET  /inventory/stock/expiring    # Expiring batches (30/15/7 days)
GET  /inventory/ledger            # Movement ledger (audit)
```

### Production
```
GET    /production/orders         # List orders
POST   /production/orders         # Create order (PRODUCTION_USER)
GET    /production/orders/{id}    # Get order
POST   /production/orders/{id}/start      # Start production
POST   /production/orders/{id}/complete   # Complete production
GET    /production/finished-goods         # List finished goods
```

### Quality
```
GET  /quality/checks              # QC history
POST /quality/checks              # Perform QC (QC_USER)
GET  /quality/pending             # Pending QC batches
GET  /quality/pass-rate           # QC pass rate (analytics)
```

### Dispatch
```
GET    /dispatch/orders           # List orders
POST   /dispatch/orders           # Create order (MANAGER)
POST   /dispatch/orders/{id}/approve    # Approve (MANAGER)
POST   /dispatch/orders/{id}/dispatch   # Dispatch (MANAGER)
GET    /dispatch/fefo-batches     # FEFO batch suggestions
```

### Reports
```
GET /reports/inventory            # Inventory report (Excel/PDF)
GET /reports/production           # Production report
GET /reports/wastage              # Wastage report
GET /reports/qc                   # QC report
GET /reports/dispatch             # Dispatch report
GET /reports/tally-sync           # Tally sync status
```

### Tally Sync
```
GET  /tally/queue                 # Sync queue status
POST /tally/retry/{id}            # Manual retry (ADMIN)
GET  /tally/statistics            # Sync statistics
```

---

## 🎨 Frontend Architecture

### Technology Stack
```
React 18
Vite (build tool)
Tailwind CSS (styling)
React Router (navigation)
React Query (API state)
Zustand (client state)
Axios (HTTP client)
```

### Screen List

#### 1. Login Screen
- Username / Password
- Role-aware redirect

#### 2. Dashboard (Role-specific)
- CEO: KPIs, expiry risk, recent production
- Production Manager: Active orders, yield %
- Store Manager: Stock levels, expiry alerts

#### 3. Inventory Screen
- Tabs: Raw Materials, Finished Goods
- Batch-wise table with filters
- Color-coded expiry (Green/Orange/Red)
- Actions: Add receipt (STORE_USER)

#### 4. Production Screen
- Create production order
- Material availability check
- Start/complete production
- Wastage entry

#### 5. Quality Screen
- Pending QC batches
- QC form (PASS/FAIL)
- Remarks mandatory on FAIL

#### 6. Dispatch Screen
- Available finished goods
- FEFO batch suggestion
- Manager approval flow

#### 7. Tally Sync Screen
- Sync queue status
- Pending/Success/Failed counts
- Manual retry button
- Payload & error view

#### 8. Reports Screen
- Select report type
- Date range filter
- Export Excel/PDF

---

## 🚀 Deployment

### Docker Setup
```dockerfile
# Backend
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# Frontend
FROM node:18-alpine
WORKDIR /app
COPY package*.json .
RUN npm ci
COPY . .
RUN npm run build
CMD ["npm", "run", "preview"]
```

### Environment Variables
```bash
# .env.production
DATABASE_URL=postgresql://user:pass@db:5432/erp
SECRET_KEY=production-secret-key
ENVIRONMENT=production
DEBUG=false
TALLY_BASE_URL=http://tally-server:9000
REDIS_URL=redis://redis:6379/0
```

### Docker Compose
```yaml
version: '3.8'
services:
  backend:
    build: ./erp-backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - db
      - redis

  frontend:
    build: ./erp-frontend
    ports:
      - "3000:3000"

  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=operational_erp
      - POSTGRES_USER=erp_user
      - POSTGRES_PASSWORD=erp_password

  redis:
    image: redis:7-alpine

  celery:
    build: ./erp-backend
    command: celery -A app.tasks worker -l info
    depends_on:
      - redis
      - db

volumes:
  postgres_data:
```

---

## 📝 Next Steps

1. **Complete API Routes** (in progress)
2. **Build React Frontend** (screens listed above)
3. **Write Unit Tests**
4. **Setup CI/CD Pipeline**
5. **Load Testing**
6. **Security Audit**
7. **Production Deployment**

---

## 🎯 Quality Bar

This ERP must:
- ✅ Survive daily factory use
- ✅ Handle bad data gracefully
- ✅ Never lose stock integrity
- ✅ Never break compliance
- ✅ Be audit-ready
- ✅ Deploy without refactor

**Built for:** V H Agro Foods Pvt Ltd  
**Status:** Production-Ready Architecture Complete  
**Next:** API Routes → Frontend → Deployment
