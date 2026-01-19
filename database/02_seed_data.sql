-- ========================================
-- OPERATIONAL ERP - SEED DATA
-- Demo/Test Data for V H Agro Foods
-- ========================================

-- ========================================
-- 1. INSERT DEMO USERS
-- ========================================
INSERT INTO users (id, username, email, full_name, role, is_active) VALUES
('11111111-1111-1111-1111-111111111111', 'admin', 'admin@vhagro.com', 'Admin User', 'ADMIN', TRUE),
('22222222-2222-2222-2222-222222222222', 'manager', 'manager@vhagro.com', 'Production Manager', 'MANAGER', TRUE),
('33333333-3333-3333-3333-333333333333', 'production', 'production@vhagro.com', 'Production User', 'PRODUCTION_USER', TRUE),
('44444444-4444-4444-4444-444444444444', 'store', 'store@vhagro.com', 'Store User', 'STORE_USER', TRUE),
('55555555-5555-5555-5555-555555555555', 'qc', 'qc@vhagro.com', 'QC Inspector', 'QC_USER', TRUE);

-- ========================================
-- 2. INSERT PRODUCTS
-- ========================================

-- Raw Materials
INSERT INTO products (id, product_code, product_name, product_type, category, unit_of_measure, shelf_life_days, description) VALUES
('a1111111-1111-1111-1111-111111111111', 'RM-CORN-001', 'Fresh Corn', 'RAW_MATERIAL', 'Vegetables', 'kg', 30, 'Fresh corn for processing'),
('a2222222-2222-2222-2222-222222222222', 'RM-VEG-001', 'Fresh Vegetables Mix', 'RAW_MATERIAL', 'Vegetables', 'kg', 15, 'Mixed vegetables for production'),
('a3333333-3333-3333-3333-333333333333', 'RM-POTATO-001', 'Fresh Potatoes', 'RAW_MATERIAL', 'Vegetables', 'kg', 45, 'Fresh potatoes for fries'),
('a4444444-4444-4444-4444-444444444444', 'PKG-BOX-001', 'Packaging Boxes', 'PACKAGING', 'Packaging', 'units', NULL, 'Corrugated packaging boxes');

-- Finished Goods
INSERT INTO products (id, product_code, product_name, product_type, category, unit_of_measure, shelf_life_days, description) VALUES
('b1111111-1111-1111-1111-111111111111', 'FG-BABYCORN-001', 'Frozen Baby Corn', 'FINISHED_GOOD', 'Frozen Vegetables', 'kg', 365, 'Premium frozen baby corn'),
('b2222222-2222-2222-2222-222222222222', 'FG-SWEETCORN-001', 'Frozen Sweet Corn', 'FINISHED_GOOD', 'Frozen Vegetables', 'kg', 365, 'Premium frozen sweet corn'),
('b3333333-3333-3333-3333-333333333333', 'FG-FRIES-001', 'Frozen French Fries', 'FINISHED_GOOD', 'Frozen Snacks', 'kg', 180, 'Crispy frozen french fries'),
('b4444444-4444-4444-4444-444444444444', 'FG-ROLLS-001', 'Frozen Spring Rolls', 'FINISHED_GOOD', 'Frozen Snacks', 'units', 90, 'Vegetable spring rolls');

-- ========================================
-- 3. INSERT INVENTORY STOCK
-- ========================================

-- Raw Materials Stock
INSERT INTO inventory_stock (product_id, batch_number, quantity, available_quantity, reserved_quantity, unit_of_measure, manufacturing_date, expiry_date, storage_location, status) VALUES
('a1111111-1111-1111-1111-111111111111', 'RM-CORN-20240115', 450, 450, 0, 'kg', '2024-01-15', '2024-02-14', 'Cold Storage A', 'AVAILABLE'),
('a2222222-2222-2222-2222-222222222222', 'RM-VEG-20240118', 320, 320, 0, 'kg', '2024-01-18', '2024-02-02', 'Cold Storage B', 'AVAILABLE'),
('a3333333-3333-3333-3333-333333333333', 'RM-POTATO-20240110', 680, 500, 180, 'kg', '2024-01-10', '2024-02-24', 'Cold Storage A', 'AVAILABLE'),
('a4444444-4444-4444-4444-444444444444', 'PKG-BOX-20240101', 1000, 1000, 0, 'units', '2024-01-01', NULL, 'Dry Storage', 'AVAILABLE');

-- Finished Goods Stock (some expiring soon!)
INSERT INTO inventory_stock (product_id, batch_number, quantity, available_quantity, reserved_quantity, unit_of_measure, manufacturing_date, expiry_date, storage_location, status) VALUES
('b1111111-1111-1111-1111-111111111111', 'FG-BC-20240105', 280, 280, 0, 'kg', '2024-01-05', '2024-01-25', 'Freezer Zone 1', 'AVAILABLE'),
('b2222222-2222-2222-2222-222222222222', 'FG-SC-20240108', 350, 350, 0, 'kg', '2024-01-08', '2024-01-28', 'Freezer Zone 1', 'AVAILABLE'),
('b3333333-3333-3333-3333-333333333333', 'FG-FF-20240112', 420, 420, 0, 'kg', '2024-01-12', '2024-07-10', 'Freezer Zone 2', 'AVAILABLE'),
('b4444444-4444-4444-4444-444444444444', 'FG-SR-20240115', 250, 200, 50, 'units', '2024-01-15', '2024-04-14', 'Freezer Zone 2', 'AVAILABLE');

-- More batches with different expiry dates
INSERT INTO inventory_stock (product_id, batch_number, quantity, available_quantity, reserved_quantity, unit_of_measure, manufacturing_date, expiry_date, storage_location, status) VALUES
('b1111111-1111-1111-1111-111111111111', 'FG-BC-20240118', 500, 500, 0, 'kg', '2024-01-18', '2025-01-18', 'Freezer Zone 1', 'AVAILABLE'),
('b2222222-2222-2222-2222-222222222222', 'FG-SC-20240119', 450, 450, 0, 'kg', '2024-01-19', '2025-01-19', 'Freezer Zone 1', 'AVAILABLE');

-- ========================================
-- 4. INSERT PRODUCTION ORDERS
-- ========================================
INSERT INTO production_orders (id, order_number, product_id, planned_quantity, actual_quantity, wastage_quantity, unit_of_measure, production_date, batch_number, status, started_at, completed_at, created_by) VALUES
('c1111111-1111-1111-1111-111111111111', 'PO-20240119-001', 'b1111111-1111-1111-1111-111111111111', 500, 480, 20, 'kg', '2024-01-19', 'FG-BC-20240119', 'COMPLETED', '2024-01-19 06:00:00', '2024-01-19 10:30:00', '33333333-3333-3333-3333-333333333333'),
('c2222222-2222-2222-2222-222222222222', 'PO-20240119-002', 'b2222222-2222-2222-2222-222222222222', 300, NULL, NULL, 'kg', '2024-01-19', NULL, 'IN_PROGRESS', '2024-01-19 11:00:00', NULL, '33333333-3333-3333-3333-333333333333'),
('c3333333-3333-3333-3333-333333333333', 'PO-20240120-001', 'b3333333-3333-3333-3333-333333333333', 400, NULL, NULL, 'kg', '2024-01-20', NULL, 'DRAFT', NULL, NULL, '33333333-3333-3333-3333-333333333333'),
('c4444444-4444-4444-4444-444444444444', 'PO-20240118-001', 'b1111111-1111-1111-1111-111111111111', 350, 335, 15, 'kg', '2024-01-18', 'FG-BC-20240118', 'COMPLETED', '2024-01-18 06:00:00', '2024-01-18 10:00:00', '33333333-3333-3333-3333-333333333333'),
('c5555555-5555-5555-5555-555555555555', 'PO-20240117-001', 'b2222222-2222-2222-2222-222222222222', 450, 438, 12, 'kg', '2024-01-17', 'FG-SC-20240117', 'COMPLETED', '2024-01-17 06:00:00', '2024-01-17 11:00:00', '33333333-3333-3333-3333-333333333333');

-- ========================================
-- 5. INSERT QUALITY CHECKS
-- ========================================
INSERT INTO quality_checks (batch_number, product_id, check_date, result, remarks, checked_by) VALUES
('FG-BC-20240119', 'b1111111-1111-1111-1111-111111111111', '2024-01-19 10:45:00', 'PASS', 'All quality parameters within acceptable range', '55555555-5555-5555-5555-555555555555'),
('FG-BC-20240118', 'b1111111-1111-1111-1111-111111111111', '2024-01-18 10:15:00', 'PASS', 'Good quality, no issues', '55555555-5555-5555-5555-555555555555'),
('FG-SC-20240117', 'b2222222-2222-2222-2222-222222222222', '2024-01-17 11:15:00', 'PASS', 'Excellent quality', '55555555-5555-5555-5555-555555555555'),
('FG-FF-20240112', 'b3333333-3333-3333-3333-333333333333', '2024-01-12 09:30:00', 'FAIL', 'Packaging integrity compromised', '55555555-5555-5555-5555-555555555555'),
('FG-SR-20240115', 'b4444444-4444-4444-4444-444444444444', '2024-01-15 14:00:00', 'PASS', 'Quality approved for dispatch', '55555555-5555-5555-5555-555555555555');

-- ========================================
-- 6. INSERT DISPATCH ORDERS
-- ========================================
INSERT INTO dispatch_orders (id, dispatch_number, customer_name, customer_contact, dispatch_date, total_items, total_quantity, status, approved_by, approved_at, dispatched_at, created_by) VALUES
('e1111111-1111-1111-1111-111111111111', 'DO-20240119-001', 'ABC Supermarket Chain', '+91-9876543210', '2024-01-19', 3, 850, 'DISPATCHED', '22222222-2222-2222-2222-222222222222', '2024-01-19 09:00:00', '2024-01-19 11:00:00', '44444444-4444-4444-4444-444444444444'),
('e2222222-2222-2222-2222-222222222222', 'DO-20240119-002', 'XYZ Retail Stores', '+91-9876543211', '2024-01-19', 2, 650, 'APPROVED', '22222222-2222-2222-2222-222222222222', '2024-01-19 10:30:00', NULL, '44444444-4444-4444-4444-444444444444'),
('e3333333-3333-3333-3333-333333333333', 'DO-20240120-001', 'PQR Food Mart', '+91-9876543212', '2024-01-20', 4, 1200, 'DRAFT', NULL, NULL, NULL, '44444444-4444-4444-4444-444444444444');

-- ========================================
-- 7. INSERT DISPATCH ITEMS
-- ========================================
INSERT INTO dispatch_items (dispatch_order_id, product_id, batch_number, quantity, unit_of_measure) VALUES
-- DO-20240119-001 items
('e1111111-1111-1111-1111-111111111111', 'b1111111-1111-1111-1111-111111111111', 'FG-BC-20240105', 280, 'kg'),
('e1111111-1111-1111-1111-111111111111', 'b2222222-2222-2222-2222-222222222222', 'FG-SC-20240108', 350, 'kg'),
('e1111111-1111-1111-1111-111111111111', 'b4444444-4444-4444-4444-444444444444', 'FG-SR-20240115', 220, 'units'),
-- DO-20240119-002 items
('e2222222-2222-2222-2222-222222222222', 'b3333333-3333-3333-3333-333333333333', 'FG-FF-20240112', 420, 'kg'),
('e2222222-2222-2222-2222-222222222222', 'b4444444-4444-4444-4444-444444444444', 'FG-SR-20240115', 230, 'units');

-- ========================================
-- 8. INSERT TALLY SYNC QUEUE
-- ========================================
INSERT INTO tally_sync_queue (event_type, erp_reference, tally_voucher_number, status, retry_count, error_message, synced_at) VALUES
('PURCHASE', 'RM-CORN-20240115', 'TVN-2024-001', 'SUCCESS', 0, NULL, '2024-01-15 14:30:00'),
('SALES', 'DO-20240119-001', 'TVN-2024-002', 'SUCCESS', 0, NULL, '2024-01-19 11:15:00'),
('PURCHASE', 'RM-VEG-20240118', NULL, 'FAILED', 2, 'Connection timeout to Tally server', NULL),
('SALES', 'DO-20240119-002', NULL, 'PENDING', 0, NULL, NULL),
('PRODUCTION', 'PO-20240119-001', 'TVN-2024-003', 'SUCCESS', 0, NULL, '2024-01-19 10:45:00');

-- ========================================
-- 9. INSERT STOCK MOVEMENT LEDGER
-- ========================================
INSERT INTO stock_movement_ledger (product_id, batch_number, movement_type, quantity, unit_of_measure, reference_number, reference_type, notes, created_by) VALUES
-- Raw material receipts
('a1111111-1111-1111-1111-111111111111', 'RM-CORN-20240115', 'RECEIPT', 450, 'kg', 'PO-2024-001', 'PURCHASE_ORDER', 'Fresh corn received from supplier', '44444444-4444-4444-4444-444444444444'),
('a2222222-2222-2222-2222-222222222222', 'RM-VEG-20240118', 'RECEIPT', 320, 'kg', 'PO-2024-002', 'PURCHASE_ORDER', 'Vegetables received', '44444444-4444-4444-4444-444444444444'),
-- Production consumption
('a1111111-1111-1111-1111-111111111111', 'RM-CORN-20240115', 'PRODUCTION_OUT', -500, 'kg', 'PO-20240119-001', 'PRODUCTION_ORDER', 'Used in production', '33333333-3333-3333-3333-333333333333'),
-- Finished goods production
('b1111111-1111-1111-1111-111111111111', 'FG-BC-20240119', 'PRODUCTION_IN', 480, 'kg', 'PO-20240119-001', 'PRODUCTION_ORDER', 'Production output', '33333333-3333-3333-3333-333333333333'),
-- Dispatch movements
('b1111111-1111-1111-1111-111111111111', 'FG-BC-20240105', 'DISPATCH', -280, 'kg', 'DO-20240119-001', 'DISPATCH_ORDER', 'Dispatched to customer', '44444444-4444-4444-4444-444444444444');

-- ========================================
-- COMPLETED!
-- ========================================
-- Now update frontend .env and restart
