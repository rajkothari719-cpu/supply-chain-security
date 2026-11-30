import pandas as pd
import networkx as nx
from sqlalchemy import create_engine

# 1. Connect to your MySQL database
db_user = 'root'
db_password = 'password'  # Replace with your password
db_host = 'localhost'
db_port = '3306'
db_name = 'supply_chain_security_db'

print("Connecting to database...")
engine = create_engine(f'mysql+mysqlconnector://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}')

# 2. Query the supplier relationships from your shipments table
# We are extracting the 'origin' and 'destination' to form our graph edges
print("Fetching shipment routing data...")
query = "SELECT origin_supplier_id, destination_id FROM shipments"
df = pd.read_sql(query, con=engine)

# 3. Initialize the Directed Graph
supplier_network = nx.DiGraph()

# 4. Add edges (relationships) from the dataframe
# zip() combines the two columns into pairs like ("S4", "C9")
edges = list(zip(df['origin_supplier_id'], df['destination_id']))
supplier_network.add_edges_from(edges)

# 5. Print network statistics to verify it built correctly!
print("\n--- NE TWORK GRAPH SUCCESSFULLY BUILT ---")
print(f"Total Unique Nodes (Suppliers & Customers): {supplier_network.number_of_nodes()}")
print(f"Total Directed Edges (Unique Supply Routes): {supplier_network.number_of_edges()}")

# Let's test a real relationship from your dataset
try:
    # Checking if a valid path exists between supplier S4 and customer C9
    is_valid = nx.has_path(supplier_network, "S4", "C9")
    print(f"\nIs there a valid supply path from S4 to C9? : {is_valid}")
except nx.NodeNotFound:
    print("\nOne of the test nodes does not exist in the graph.")