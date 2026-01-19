# ERP Architecture Documentation

## 🏛️ System Architecture

### Design Philosophy

This ERP system follows **Odoo-inspired architecture** with:
- **Transaction-First Approach** - All operations are atomic
- **Event-Driven State Management** - Models trigger cascading updates
- **Immutable Audit Trail** - History cannot be altered
- **Role-Based Security** - Permissions at every layer

---

## 📦 Application Structure

```
backend/
├── config/                 # Django project configuration
│   ├── settings.py        # Environment-based settings
│   ├── urls.py            # Root URL routing
│   ├── wsgi.py            # WSGI entry point
│   └── celery.py          # Background task config
│
├── core/                   # Core ERP functionality
│   ├── models.py          # User, Roles, AuditLog, BaseModel
│   └── admin.py           # Admin customization
│
├── products/               # Product Master Management
│   ├── models.py          # Product, ProductCategory
│   ├── serializers.py     # API serialization
│   ├── views.py           # REST API endpoints
│   └── admin.py           # Admin interface
│
├── inventory/              # Inventory & Stock Management
│   ├── models.py          # RawMaterialReceipt, InventoryStock
│   ├── serializers.py     # API serialization
│   ├── views.py           # REST API endpoints
│   ├── tasks.py           # Celery background tasks
│   └── admin.py           # Admin interface
│
├── production/             # Manufacturing Operations
│   ├── models.py          # ProductionOrder, Consumption, FinishedGoods
│   ├── serializers.py     # API serialization
│   ├── views.py           # REST API endpoints
│   └── admin.py           # Admin interface
│
└── quality/                # Quality Control
    ├── models.py          # QualityCheck
    ├── serializers.py     # API serialization
    ├── views.py           # REST API endpoints
    └── admin.py           # Admin interface
```

---

## 🔄 Data Flow Diagrams

### 1. Raw Material Intake Flow

```
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Create Raw Material Receipt                        │
├─────────────────────────────────────────────────────────────┤
│ User (STORE_USER) creates receipt via API                  │
│   ↓                                                         │
│ Validation:                                                 │
│   - Product must be RAW_MATERIAL                           │
│   - Batch number unique per product                        │
│   - Expiry date in future                                  │
│   - Quantity > 0                                           │
│   ↓                                                         │
│ @transaction.atomic                                        │
│   ↓                                                         │
│ 1. Save RawMaterialReceipt                                 │
│ 2. Auto-create InventoryStock entry                        │
│ 3. Log AuditLog                                            │
│   ↓                                                         │
│ COMMIT or ROLLBACK (if any step fails)                    │
└─────────────────────────────────────────────────────────────┘
```

### 2. Production Order Lifecycle

```
┌─────────────────────────────────────────────────────────────┐
│ STATE MACHINE: Production Order                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ DRAFT ──────────────────────────────────────────────────► │
│   │                                                         │
│   │ can_start() validation                                 │
│   │  - Check raw material availability                     │
│   │  - Check BOM requirements defined                      │
│   ↓                                                         │
│ CONFIRMED                                                   │
│   │                                                         │
│   │ start_production()                                     │
│   │  @transaction.atomic                                   │
│   │   1. Reserve raw materials (FEFO order)               │
│   │   2. Update status to IN_PROGRESS                     │
│   ↓                                                         │
│ IN_PROGRESS ──────────────────────────────────────────────► CANCELLED
│   │                                          cancel()      │
│   │ complete_production()                                  │
│   │  @transaction.atomic                                   │
│   │   1. Consume reserved materials                       │
│   │   2. Update ProductionConsumption.actual_quantity     │
│   │   3. Create FinishedGoodsBatch (QC PENDING)          │
│   │   4. Update status to COMPLETED                       │
│   ↓                                                         │
│ COMPLETED                                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3. Quality Control Flow

```
┌─────────────────────────────────────────────────────────────┐
│ IMMUTABLE QC PROCESS                                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ FinishedGoodsBatch created (qc_status=PENDING)            │
│   ↓                                                         │
│ QC_USER performs inspection                                │
│   ↓                                                         │
│ Create QualityCheck record                                 │
│   - qc_result: PASS or FAIL                                │
│   - remarks: observations                                  │
│   ↓                                                         │
│ @transaction.atomic                                        │
│   ↓                                                         │
│ IF PASS:                                                    │
│   1. FinishedGoodsBatch.qc_status = PASS                  │
│   2. FinishedGoodsBatch.available_quantity = quantity_produced
│   3. Goods now available for dispatch                     │
│                                                             │
│ IF FAIL:                                                    │
│   1. FinishedGoodsBatch.qc_status = FAIL                  │
│   2. FinishedGoodsBatch.available_quantity = 0            │
│   3. Goods blocked from dispatch                          │
│   ↓                                                         │
│ QualityCheck record is IMMUTABLE                           │
│   - Cannot UPDATE                                          │
│   - Cannot DELETE                                          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🗄️ Database Design Principles

### 1. UUID Primary Keys

**Why UUIDs over Auto-increment IDs?**

```python
id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
```

- **Distributed systems ready** - No ID collision in multi-tenant future
- **Security** - Cannot guess sequential IDs
- **Merge-friendly** - Can generate IDs client-side
- **API-friendly** - Opaque identifiers in URLs

### 2. Soft Deletes

**Why Soft Delete?**

```python
is_deleted = models.BooleanField(default=False, db_index=True)
deleted_at = models.DateTimeField(null=True, blank=True)
```

- **Referential Integrity** - FK relationships preserved
- **Audit Trail** - Can trace why/when deleted
- **Undo Capability** - Can restore if needed
- **Compliance** - Regulatory requirements for data retention

### 3. Check Constraints

**Why Database-level Constraints?**

```python
constraints = [
    models.CheckConstraint(
        check=models.Q(available_quantity__gte=0),
        name='no_negative_available_stock'
    )
]
```

- **Last Line of Defense** - Even if application logic fails
- **Data Integrity** - Enforced at DB level
- **Multi-application Safety** - Works across all apps accessing DB
- **Performance** - DB can optimize queries knowing constraints

### 4. Unique Constraints with Conditions

**Why Conditional Uniqueness?**

```python
constraints = [
    models.UniqueConstraint(
        fields=['product', 'batch_number'],
        condition=models.Q(is_deleted=False),
        name='unique_product_batch_active'
    )
]
```

- **Soft Delete Compatible** - Uniqueness only for active records
- **Reuse Capability** - Can "delete" and create again with same values
- **Historical Data** - Deleted records don't block new ones

---

## 🔒 Security Architecture

### Multi-Layer Permission System

#### Layer 1: Django Authentication

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
}
```

**JWT Tokens provide:**
- Stateless authentication
- Token expiry (60 min access, 7 days refresh)
- Automatic rotation

#### Layer 2: Role-Based Permissions

```python
class User(AbstractUser):
    role = models.CharField(choices=UserRole.choices)
    
    def can_modify_inventory(self):
        return self.role in [UserRole.STORE_USER, UserRole.ADMIN]
```

**Enforced in:**
- Model methods (business logic)
- ViewSet `perform_*` methods
- Custom permission classes

#### Layer 3: Model-Level Validation

```python
def clean(self):
    """Validation before save"""
    if self.product.product_type != ProductType.RAW_MATERIAL:
        raise ValidationError("Only raw materials allowed")
```

**Prevents:**
- Invalid data at model level
- Bypassing API validations
- Django admin mistakes

#### Layer 4: Transaction Safety

```python
@transaction.atomic
def start_production(self, user):
    # If ANY step fails, ALL steps rollback
    for requirement in self.raw_material_consumptions:
        batch.reserve_quantity(requirement.planned_quantity)
```

**Ensures:**
- All-or-nothing operations
- No partial state
- Database consistency

---

## 📊 Audit Trail Architecture

### Three-Tier Audit System

#### Tier 1: Django Simple History

```python
history = HistoricalRecords()
```

**Captures:**
- Automatic model snapshots
- Before/after values
- Timestamp and user
- Full model history

**Use Case:** Data archaeology, compliance audits

#### Tier 2: Custom AuditLog

```python
log_audit(
    user=user,
    action='START_PRODUCTION',
    instance=order,
    remarks=f"Production started: {order.order_number}"
)
```

**Captures:**
- Business operations
- User actions
- Contextual remarks
- IP addresses (extendable)

**Use Case:** Business intelligence, operational tracking

#### Tier 3: Django Logging

```python
logger.info(f"Production order {self.order_number} started by {user.username}")
```

**Captures:**
- System events
- Technical operations
- Errors and exceptions

**Use Case:** Debugging, system monitoring

---

## 🔄 Background Tasks Architecture

### Celery Task Queue

#### Worker Architecture

```
┌─────────────┐
│   Django    │
│  Web Server │
└──────┬──────┘
       │ Trigger
       ↓
┌─────────────┐       ┌─────────────┐
│    Redis    │◄──────│   Celery    │
│   (Broker)  │       │   Worker    │
└─────────────┘       └─────────────┘
       ↓
┌─────────────┐
│  Task Queue │
│  - Expired  │
│  - Low Stock│
│  - Alerts   │
└─────────────┘
```

#### Scheduled Tasks

```python
app.conf.beat_schedule = {
    'check-expired-inventory': {
        'task': 'inventory.tasks.check_expired_inventory',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
    'check-low-stock': {
        'task': 'inventory.tasks.check_low_stock',
        'schedule': crontab(hour='*/6'),  # Every 6 hours
    },
}
```

**Benefits:**
- Non-blocking operations
- Scheduled maintenance tasks
- Scalable to multiple workers
- Fault-tolerant (Redis persistence)

---

## 🎯 Performance Optimizations

### 1. Database Indexes

```python
indexes = [
    models.Index(fields=['product', 'batch_number']),
    models.Index(fields=['expiry_date', 'status']),
]
```

**Why:**
- Fast lookups on common queries
- FEFO queries (order by expiry_date)
- Status filtering

### 2. Select Related / Prefetch Related

```python
queryset = InventoryStock.objects.select_related('product')
```

**Why:**
- Reduce N+1 queries
- Single JOIN instead of multiple queries
- API serialization performance

### 3. Pagination

```python
'PAGE_SIZE': 50
```

**Why:**
- Prevent loading entire tables
- Better API response times
- Reduce memory usage

### 4. Connection Pooling

```python
'CONN_MAX_AGE': 600  # 10 minutes
```

**Why:**
- Reuse database connections
- Reduce connection overhead
- Better throughput under load

---

## 🧪 Testing Strategy

### Test Pyramid

```
       /\
      /  \     Integration Tests (API endpoints)
     /────\
    /      \   Unit Tests (Model methods)
   /        \  
  /──────────\ Database Tests (Constraints, Transactions)
```

### Critical Test Scenarios

1. **Transaction Rollback** - Ensure atomic operations
2. **Permission Enforcement** - Role-based access
3. **Negative Stock Prevention** - DB constraint verification
4. **Batch Uniqueness** - Constraint validation
5. **QC Immutability** - Cannot modify QC records
6. **Expiry Date Validation** - Must be future
7. **FEFO Order** - Materials consumed by expiry
8. **Traceability** - Raw materials to finished goods

---

## 🚀 Deployment Considerations

### Production Checklist

- [ ] DEBUG=False
- [ ] SECRET_KEY from environment
- [ ] ALLOWED_HOSTS configured
- [ ] HTTPS enabled
- [ ] Database connection pooling
- [ ] Redis for Celery
- [ ] Celery workers running
- [ ] Celery beat scheduler running
- [ ] Static files served (WhiteNoise)
- [ ] Logging configured
- [ ] Backup strategy
- [ ] Monitoring (Sentry, etc.)

### Scaling Strategy

**Horizontal Scaling:**
- Multiple Gunicorn workers
- Multiple Celery workers
- Redis Cluster
- PostgreSQL read replicas

**Vertical Scaling:**
- Database indexes
- Query optimization
- Caching layer (Redis)
- CDN for static files

---

## 📈 Future Enhancements (Phase 3 & 4)

### Phase 3: Advanced Workflows
- Multi-level approval chains
- Email/SMS notifications
- Scheduled report generation
- Advanced search (Elasticsearch)
- Data export (CSV, Excel, PDF)

### Phase 4: Analytics & Dashboards
- Real-time dashboards (WebSockets)
- Predictive analytics (ML for demand forecasting)
- Advanced reporting (BI integration)
- Mobile app (React Native)

---

**This architecture is designed for SCALE, RELIABILITY, and MAINTAINABILITY.**

It's not a prototype - it's production-ready ERP infrastructure.
