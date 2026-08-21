import pandas as pd
from sqlalchemy import create_engine

# ==========================================
# 1. Database Connection Setup
# ==========================================
# Replace 'your_mysql_password' with your actual MySQL password
DB_USER = 'root'
DB_PASSWORD = 'your_mysql_password'
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'supply_chain_security_db'

print("Connecting to MySQL Database...")
engine = create_engine(f'mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

# ==========================================
# 2. Extract: Load the Raw CSV Dataset
# ==========================================
CSV_FILE_PATH = 'data/Raw/trust_chain_dataset.csv'

try:
    print(f"Loading dataset from {CSV_FILE_PATH}...")
    df = pd.read_csv(CSV_FILE_PATH)
    print(f"Successfully loaded {len(df)} rows.")
except FileNotFoundError:
    print(f"Error: Could not find {CSV_FILE_PATH}. Please ensure the file exists.")
    exit()

# ==========================================
# 3. Transform & Load: Suppliers Table (Static Core Data)
# ==========================================
suppliers_data = [
    {'supplier_id': 'S1', 'supplier_name': 'Alpha Semiconductor Foundry', 'tier_level': 0, 'direct_trust_score': 1.0, 'is_verified': True},
    {'supplier_id': 'S2', 'supplier_name': 'Apex Raw Materials Ltd', 'tier_level': 0, 'direct_trust_score': 0.98, 'is_verified': True},
    {'supplier_id': 'S3', 'supplier_name': 'Bespoke Logistics Hub', 'tier_level': 1, 'direct_trust_score': 0.95, 'is_verified': True},
    {'supplier_id': 'S4', 'supplier_name': 'Shenzhen Component Freight', 'tier_level': 1, 'direct_trust_score': 0.65, 'is_verified': False},
    {'supplier_id': 'S5', 'supplier_name': 'Metro Assembly Regional', 'tier_level': 1, 'direct_trust_score': 0.92, 'is_verified': True},
    {'supplier_id': 'S9', 'supplier_name': 'Global Transshipment Hub', 'tier_level': 1, 'direct_trust_score': 0.85, 'is_verified': True},
    {'supplier_id': 'S10', 'supplier_name': 'Pacific Assembly Depot', 'tier_level': 2, 'direct_trust_score': 0.88, 'is_verified': True},
    {'supplier_id': 'S6', 'supplier_name': 'East Coast Distribution Center', 'tier_level': 2, 'direct_trust_score': 0.88, 'is_verified': True},
    {'supplier_id': 'S7', 'supplier_name': 'Central Freight Logistics', 'tier_level': 2, 'direct_trust_score': 0.91, 'is_verified': True},
    {'supplier_id': 'S8', 'supplier_name': 'Midwest Quarantine Warehouse', 'tier_level': 2, 'direct_trust_score': 0.84, 'is_verified': True}
]
suppliers_df = pd.DataFrame(suppliers_data)
print("Populating 'suppliers' table...")
suppliers_df.to_sql(name='suppliers', con=engine, if_exists='replace', index=False)

# ==========================================
# 4. Transform & Load: Logistics Routes
# ==========================================
routes_data = [
    {'route_id': 1, 'start_node': 'S1', 'end_node': 'S3', 'max_flow_capacity': 150},
    {'route_id': 2, 'start_node': 'S1', 'end_node': 'S4', 'max_flow_capacity': 200},
    {'route_id': 3, 'start_node': 'S2', 'end_node': 'S4', 'max_flow_capacity': 180},
    {'route_id': 4, 'start_node': 'S2', 'end_node': 'S5', 'max_flow_capacity': 220},
    {'route_id': 5, 'start_node': 'S3', 'end_node': 'S6', 'max_flow_capacity': 140},
    {'route_id': 6, 'start_node': 'S4', 'end_node': 'S6', 'max_flow_capacity': 120},
    {'route_id': 7, 'start_node': 'S4', 'end_node': 'S7', 'max_flow_capacity': 160},
    {'route_id': 8, 'start_node': 'S5', 'end_node': 'S7', 'max_flow_capacity': 190},
    {'route_id': 9, 'start_node': 'S6', 'end_node': 'S8', 'max_flow_capacity': 250},
    {'route_id': 10, 'start_node': 'S7', 'end_node': 'S8', 'max_flow_capacity': 300}
]
routes_df = pd.DataFrame(routes_data)
print("Populating 'logistics_routes' table...")
routes_df.to_sql(name='logistics_routes', con=engine, if_exists='replace', index=False)

# ==========================================
# 5. Transform & Load: Shipments Table
# ==========================================
print("Transforming and populating 'shipments' table (10,348 rows)...")
# Map the CSV columns to match your MySQL shipments table exactly
shipments_df = pd.DataFrame({
    'shipment_id': df['Transaction Hash'],
    'origin_supplier_id': df.get('Origin Supplier', 'S1'), # Defaults to S1 if column missing
    'destination_id': df.get('Destination', 'S6'),         # Defaults to S6 if column missing
    'item_id': df['Item ID'],
    'shipment_status': df['Smart Contract Status'],
    'rsa_signature': df['Transaction Hash'], # Dummy mapping for Person 1's unit
    'compliance_passed': df['Compliance Check'].astype(bool),
    'fraud_indicator': df['Fraud Indicator'].astype(bool)
})
# Append data in chunks so it doesn't crash memory
shipments_df.to_sql(name='shipments', con=engine, if_exists='append', index=False, chunksize=1000)

# ==========================================
# 6. Transform & Load: Shipment Telemetry Table
# ==========================================
print("Transforming and populating 'shipment_telemetry' table...")
telemetry_df = pd.DataFrame({
    'shipment_id': df['Transaction Hash'],
    'gps_coordinates': df['Location'],
    'temperature': df['Temperature'],
    'humidity': df['Humidity'],
    'vibration_metric': df.get('Vibration', 0.05) # Add default if missing in CSV
})
telemetry_df.to_sql(name='shipment_telemetry', con=engine, if_exists='append', index=False, chunksize=1000)

print("ETL Process Complete! All data successfully loaded into MySQL.")
