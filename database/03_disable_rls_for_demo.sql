-- ========================================
-- DISABLE RLS FOR DEMO MODE
-- Run this to allow frontend access without login
-- ========================================

-- Disable RLS temporarily for demo
ALTER TABLE users DISABLE ROW LEVEL SECURITY;
ALTER TABLE products DISABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_stock DISABLE ROW LEVEL SECURITY;
ALTER TABLE production_orders DISABLE ROW LEVEL SECURITY;
ALTER TABLE quality_checks DISABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_orders DISABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_items DISABLE ROW LEVEL SECURITY;
ALTER TABLE tally_sync_queue DISABLE ROW LEVEL SECURITY;
ALTER TABLE stock_movement_ledger DISABLE ROW LEVEL SECURITY;

-- OR keep RLS enabled but allow anonymous access
-- (Better for production)

-- Drop existing restrictive policies
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON users;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON products;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON inventory_stock;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON production_orders;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON quality_checks;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON dispatch_orders;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON dispatch_items;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON tally_sync_queue;
DROP POLICY IF EXISTS "Allow read access for authenticated users" ON stock_movement_ledger;

-- Re-enable RLS
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory_stock ENABLE ROW LEVEL SECURITY;
ALTER TABLE production_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE quality_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE dispatch_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE tally_sync_queue ENABLE ROW LEVEL SECURITY;
ALTER TABLE stock_movement_ledger ENABLE ROW LEVEL SECURITY;

-- Create permissive policies that allow anonymous access for demo
CREATE POLICY "Allow all access for demo" ON users FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON products FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON inventory_stock FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON production_orders FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON quality_checks FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON dispatch_orders FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON dispatch_items FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON tally_sync_queue FOR ALL USING (true);
CREATE POLICY "Allow all access for demo" ON stock_movement_ledger FOR ALL USING (true);

-- ========================================
-- COMPLETED!
-- Now refresh your frontend and data should load
-- ========================================
