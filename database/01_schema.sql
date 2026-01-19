-- ========================================
-- OPERATIONAL ERP - DATABASE SCHEMA
-- V H Agro Foods Pvt Ltd
-- ========================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ========================================
-- 1. USERS TABLE
-- ========================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) NOT NULL CHECK (role IN ('ADMIN', 'MANAGER', 'PRODUCTION_USER', 'STORE_USER', 'QC_USER')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ========================================
-- 2. PRODUCTS TABLE
-- ========================================
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_code VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    product_type VARCHAR(50) NOT NULL CHECK (product_type IN ('RAW_MATERIAL', 'FINISHED_GOOD', 'PACKAGING')),
    category VARCHAR(100),
    unit_of_measure VARCHAR(20) NOT NULL,
    shelf_life_days INTEGER,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ========================================
-- 3. INVENTORY STOCK TABLE
-- ========================================
CREATE TABLE inventory_stock (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    batch_number VARCHAR(100) UNIQUE NOT NULL,
    quantity DECIMAL(15, 3) NOT NULL DEFAULT 0,
    available_quantity DECIMAL(15, 3) NOT NULL DEFAULT 0,
    reserved_quantity DECIMAL(15, 3) NOT NULL DEFAULT 0,
    unit_of_measure VARCHAR(20) NOT NULL,
    manufacturing_date DATE,
    expiry_date DATE,
    storage_location VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'AVAILABLE' CHECK (status IN ('AVAILABLE', 'RESERVED', 'EXPIRED', 'BLOCKED')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for expiry date queries
CREATE INDEX idx_inventory_expiry ON inventory_stock(expiry_date) WHERE status = 'AVAILABLE';
CREATE INDEX idx_inventory_product ON inventory_stock(product_id);
CREATE INDEX idx_inventory_batch ON inventory_stock(batch_number);

-- ========================================
-- 4. PRODUCTION ORDERS TABLE
-- ========================================
CREATE TABLE production_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_number VARCHAR(100) UNIQUE NOT NULL,
    product_id UUID REFERENCES products(id) ON DELETE RESTRICT,
    planned_quantity DECIMAL(15, 3) NOT NULL,
    actual_quantity DECIMAL(15, 3),
    wastage_quantity DECIMAL(15, 3),
    unit_of_measure VARCHAR(20) NOT NULL,
    production_date DATE NOT NULL,
    batch_number VARCHAR(100),
    status VARCHAR(50) NOT NULL DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_production_status ON production_orders(status);
CREATE INDEX idx_production_date ON production_orders(production_date);

-- ========================================
-- 5. QUALITY CHECKS TABLE
-- ========================================
CREATE TABLE quality_checks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    batch_number VARCHAR(100) NOT NULL,
    product_id UUID REFERENCES products(id),
    check_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    result VARCHAR(20) NOT NULL CHECK (result IN ('PASS', 'FAIL', 'PENDING')),
    remarks TEXT,
    checked_by UUID REFERENCES users(id),
    parameters JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_qc_batch ON quality_checks(batch_number);
CREATE INDEX idx_qc_result ON quality_checks(result);

-- ========================================
-- 6. DISPATCH ORDERS TABLE
-- ========================================
CREATE TABLE dispatch_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dispatch_number VARCHAR(100) UNIQUE NOT NULL,
    customer_name VARCHAR(255) NOT NULL,
    customer_contact VARCHAR(100),
    dispatch_date DATE NOT NULL,
    total_items INTEGER DEFAULT 0,
    total_quantity DECIMAL(15, 3) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'APPROVED', 'DISPATCHED', 'CANCELLED')),
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    dispatched_at TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_dispatch_status ON dispatch_orders(status);
CREATE INDEX idx_dispatch_date ON dispatch_orders(dispatch_date);

-- ========================================
-- 7. DISPATCH ITEMS TABLE
-- ========================================
CREATE TABLE dispatch_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dispatch_order_id UUID REFERENCES dispatch_orders(id) ON DELETE CASCADE,
    product_id UUID REFERENCES products(id),
    batch_number VARCHAR(100) NOT NULL,
    quantity DECIMAL(15, 3) NOT NULL,
    unit_of_measure VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_dispatch_items_order ON dispatch_items(dispatch_order_id);

-- ========================================
-- 8. TALLY SYNC QUEUE TABLE
-- ========================================
CREATE TABLE tally_sync_queue (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(50) NOT NULL CHECK (event_type IN ('PURCHASE', 'SALES', 'PRODUCTION', 'ADJUSTMENT')),
    erp_reference VARCHAR(100) NOT NULL,
    tally_voucher_number VARCHAR(100),
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'IN_PROGRESS', 'SUCCESS', 'FAILED')),
    retry_count INTEGER DEFAULT 0,
    error_message TEXT,
    payload JSONB,
    synced_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_tally_status ON tally_sync_queue(status);
CREATE INDEX idx_tally_reference ON tally_sync_queue(erp_reference);

-- ========================================
-- 9. STOCK MOVEMENT LEDGER TABLE
-- ========================================
CREATE TABLE stock_movement_ledger (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID REFERENCES products(id),
    batch_number VARCHAR(100) NOT NULL,
    movement_type VARCHAR(50) NOT NULL CHECK (movement_type IN ('RECEIPT', 'PRODUCTION_IN', 'PRODUCTION_OUT', 'DISPATCH', 'ADJUSTMENT')),
    quantity DECIMAL(15, 3) NOT NULL,
    unit_of_measure VARCHAR(20) NOT NULL,
    reference_number VARCHAR(100),
    reference_type VARCHAR(50),
    notes TEXT,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ledger_product ON stock_movement_ledger(product_id);
CREATE INDEX idx_ledger_batch ON stock_movement_ledger(batch_number);
CREATE INDEX idx_ledger_created ON stock_movement_ledger(created_at);

-- ========================================
-- TRIGGERS FOR UPDATED_AT
-- ========================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_inventory_updated_at BEFORE UPDATE ON inventory_stock FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_production_updated_at BEFORE UPDATE ON production_orders FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_dispatch_updated_at BEFORE UPDATE ON dispatch_orders FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ========================================
-- ROW LEVEL SECURITY (RLS)
-- ========================================
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_stock ENABLE ROW LEVEL SECURITY;
ALTER TABLE production_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE quality_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE tally_sync_queue ENABLE ROW LEVEL SECURITY;
ALTER TABLE stock_movement_ledger ENABLE ROW LEVEL SECURITY;

-- Allow read access for authenticated users
CREATE POLICY "Allow read access for authenticated users" ON users FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON products FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON inventory_stock FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON production_orders FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON quality_checks FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON dispatch_orders FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON dispatch_items FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON tally_sync_queue FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Allow read access for authenticated users" ON stock_movement_ledger FOR SELECT USING (auth.role() = 'authenticated');

-- Allow all access for service role (backend)
CREATE POLICY "Allow all for service role" ON users FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON products FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON inventory_stock FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON production_orders FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON quality_checks FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON dispatch_orders FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON dispatch_items FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON tally_sync_queue FOR ALL USING (auth.role() = 'service_role');
CREATE POLICY "Allow all for service role" ON stock_movement_ledger FOR ALL USING (auth.role() = 'service_role');

-- ========================================
-- VIEWS FOR DASHBOARD KPIs
-- ========================================

-- Expiring batches view
CREATE OR REPLACE VIEW expiring_batches_view AS
SELECT 
    i.id,
    i.batch_number,
    p.product_name,
    i.available_quantity,
    i.unit_of_measure,
    i.expiry_date,
    i.storage_location,
    (i.expiry_date - CURRENT_DATE) AS days_to_expiry
FROM inventory_stock i
JOIN products p ON i.product_id = p.id
WHERE i.status = 'AVAILABLE'
    AND i.expiry_date IS NOT NULL
    AND i.expiry_date > CURRENT_DATE
    AND i.expiry_date <= CURRENT_DATE + INTERVAL '30 days'
ORDER BY i.expiry_date ASC;

-- Production statistics view
CREATE OR REPLACE VIEW production_stats_view AS
SELECT 
    DATE(production_date) AS date,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_orders,
    SUM(CASE WHEN status = 'IN_PROGRESS' THEN 1 ELSE 0 END) AS in_progress_orders,
    SUM(actual_quantity) AS total_output,
    SUM(wastage_quantity) AS total_wastage,
    ROUND(AVG(CASE WHEN planned_quantity > 0 THEN (actual_quantity / planned_quantity) * 100 ELSE 0 END), 2) AS avg_yield_pct
FROM production_orders
WHERE status IN ('IN_PROGRESS', 'COMPLETED')
GROUP BY DATE(production_date)
ORDER BY date DESC;

-- ========================================
-- COMPLETED!
-- ========================================
-- Run the next file: 02_seed_data.sql
