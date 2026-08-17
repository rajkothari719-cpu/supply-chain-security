USE supply_chain_security_db;

-- 1. Insert Suppliers (Supports Posets & Trust Decay)
INSERT INTO suppliers (supplier_id, supplier_name, tier_level, direct_trust_score, indirect_trust_score, is_verified) VALUES
('S1', 'Alpha Semiconductor Foundry', 0, 1.0000, 1.0000, TRUE),
('S2', 'Apex Raw Materials Ltd', 0, 0.9800, 0.9800, TRUE),
('S3', 'Bespoke Logistics Hub', 1, 0.9500, 0.9500, TRUE),
('S4', 'Shenzhen Component Freight', 1, 0.6500, 0.6500, FALSE),
('S5', 'Metro Assembly Regional', 1, 0.9200, 0.9200, TRUE),
('S6', 'East Coast Distribution Center', 2, 0.8800, 0.8800, TRUE),
('S7', 'Central Freight Logistics', 2, 0.9100, 0.9100, TRUE),
('S8', 'Midwest Quarantine Warehouse', 2, 0.8400, 0.8400, TRUE);

-- 2. Insert Logistics Routes (Supports Max-Flow Edmonds-Karp)
INSERT INTO logistics_routes (route_id, start_node, end_node, route_risk_level, disruption_likelihood_score, max_flow_capacity) VALUES
('R1', 'S1', 'S3', 0.0500, 0.0200, 150),
('R2', 'S1', 'S4', 0.2500, 0.1500, 200),
('R3', 'S2', 'S4', 0.2000, 0.1200, 180),
('R4', 'S2', 'S5', 0.0400, 0.0100, 220),
('R5', 'S3', 'S6', 0.0600, 0.0300, 140),
('R6', 'S4', 'S6', 0.3500, 0.2500, 120),
('R7', 'S4', 'S7', 0.3000, 0.2000, 160),
('R8', 'S5', 'S7', 0.0800, 0.0400, 190),
('R9', 'S6', 'S8', 0.1000, 0.0500, 250),
('R10', 'S7', 'S8', 0.0700, 0.0300, 300);

-- 3. Insert Shipments (Supports Provenance Tracking)
INSERT INTO shipments (shipment_id, origin_supplier_id, destination_id, item_id, shipment_status, compliance_passed, fraud_indicator) VALUES
('SH-1001', 'S1', 'S3', 'ITM-9021', 'DELIVERED', TRUE, FALSE),
('SH-1002', 'S4', 'S6', 'ITM-4410', 'FLAGGED', FALSE, TRUE),
('SH-1003', 'S2', 'S5', 'ITM-1120', 'IN_TRANSIT', TRUE, FALSE),
('SH-1004', 'S5', 'S7', 'ITM-8890', 'DELIVERED', TRUE, FALSE),
('SH-1005', 'S4', 'S7', 'ITM-3301', 'QUARANTINED', FALSE, TRUE);

-- 4. Insert Telemetry (Supports ML Decision Tree & Huffman Coding)
INSERT INTO shipment_telemetry (shipment_id, gps_coordinates, temperature, humidity, vibration_metric) VALUES
('SH-1001', '40.7128,-74.0060', 4.5, 42.0, 0.12),
('SH-1001', '40.7306,-73.9352', 5.0, 44.5, 0.15),
('SH-1002', '22.5431,114.0579', 24.8, 82.0, 0.85),
('SH-1003', '37.7749,-122.4194', 8.2, 55.0, 0.22),
('SH-1004', '34.0522,-118.2437', 18.5, 68.0, 0.31),
('SH-1005', '22.3193,114.1694', 27.5, 91.0, 0.94);