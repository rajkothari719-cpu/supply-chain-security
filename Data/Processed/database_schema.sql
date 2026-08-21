-- Create Database
CREATE DATABASE IF NOT EXISTS supply_chain_security_db;
USE supply_chain_security_db;

-- 1. Suppliers Table (Supports Supplier Relationship Validation & Trust Engine)
CREATE TABLE suppliers (
    supplier_id VARCHAR(50) PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    tier_level INT NOT NULL,
    direct_trust_score DECIMAL(5,4) DEFAULT 1.0000,
    indirect_trust_score DECIMAL(5,4) DEFAULT 1.0000,
    is_verified BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Shipments Table (Core Tracking & Provenance)
CREATE TABLE shipments (
    shipment_id VARCHAR(50) PRIMARY KEY,
    origin_supplier_id VARCHAR(50),
    destination_id VARCHAR(50),
    item_id VARCHAR(50),
    shipment_status VARCHAR(50),
    rsa_signature TEXT,
    compliance_passed BOOLEAN,
    fraud_indicator BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (origin_supplier_id) REFERENCES suppliers(supplier_id)
);

-- 3. IoT & Sensor Telemetry Table (Aligns with Smart Logistics Data)
CREATE TABLE shipment_telemetry (
    telemetry_id INT AUTO_INCREMENT PRIMARY KEY,
    shipment_id VARCHAR(50),
    gps_coordinates VARCHAR(100),
    temperature DECIMAL(5,2),
    humidity DECIMAL(5,2),
    vibration_metric DECIMAL(5,2),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
);

-- 4. Route Optimization & Risk Table
CREATE TABLE logistics_routes (
    route_id VARCHAR(50) PRIMARY KEY,
    start_node VARCHAR(50),
    end_node VARCHAR(50),
    route_risk_level DECIMAL(5,4),
    disruption_likelihood_score DECIMAL(5,4),
    max_flow_capacity INT
);

-- 5. Trust Propagation Log Table
CREATE TABLE trust_propagation_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    source_supplier_id VARCHAR(50),
    target_supplier_id VARCHAR(50),
    propagated_trust_value DECIMAL(5,4),
    decay_factor DECIMAL(4,3),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_supplier_id) REFERENCES suppliers(supplier_id),
    FOREIGN KEY (target_supplier_id) REFERENCES suppliers(supplier_id)
);