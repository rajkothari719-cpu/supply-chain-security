from __future__ import annotations

import json
import os
from typing import Dict, List, Optional, Tuple

import networkx as nx
import numpy as np
import pandas as pd

try:
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False


def fetch_shipment_routes() -> pd.DataFrame:
    required = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_NAME"]
    have_creds = SQLALCHEMY_AVAILABLE and all(os.environ.get(k) for k in required)

    if have_creds:
        db_user = os.environ["DB_USER"]
        db_password = os.environ["DB_PASSWORD"]
        db_host = os.environ["DB_HOST"]
        db_port = os.environ.get("DB_PORT", "3306")
        db_name = os.environ["DB_NAME"]

        engine = create_engine(
            f"mysql+mysqlconnector://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        )
        try:
            query = text(
                "SELECT DISTINCT origin_supplier_id, destination_id FROM shipments"
            )
            with engine.connect() as conn:
                df = pd.read_sql(query, con=conn)
            engine.dispose()
            if not df.empty:
                return df
            print("[warn] Query returned no rows; falling back to synthetic topology.")
        except Exception as exc:
            print(f"[warn] DB fetch failed ({exc}); falling back to synthetic topology.")

    print(
        "[info] Using synthetic demo route topology. "
        "Set DB_USER / DB_PASSWORD / DB_HOST / DB_NAME to use real routes."
    )
    return pd.DataFrame(
        {
            "origin_supplier_id": ["SUP-SRC", "SUP-SRC", "SUP-A", "SUP-A", "SUP-B"],
            "destination_id": ["SUP-A", "SUP-B", "SUP-B", "SUP-SINK", "SUP-SINK"],
        }
    )


def load_manual_capacities(path: str) -> Dict[Tuple[str, str], float]:
    """
    Optional override: capacities entered manually via the frontend.
    Expected JSON shape: [{"origin": ..., "destination": ..., "capacity": ...}, ...]
    Any route not listed here gets a simulated capacity instead.
    """
    if not os.path.exists(path):
        return {}

    with open(path, "r") as f:
        raw = json.load(f)

    capacities: Dict[Tuple[str, str], float] = {}
    for entry in raw:
        try:
            origin = str(entry["origin"])
            destination = str(entry["destination"])
            capacity = float(entry["capacity"])
        except (KeyError, TypeError, ValueError):
            print(f"[warn] Skipping malformed capacity entry: {entry}")
            continue
        capacities[(origin, destination)] = max(0.0, capacity)

    return capacities


def generate_synthetic_capacities(
    edges: List[Tuple[str, str]], seed: int = 42
) -> Dict[Tuple[str, str], float]:
    """
    Simulated capacities with a realistic right-skew (many modest routes,
    a few large trunk lines) instead of flat uniform noise, and a mild
    boost for routes between well-connected hub nodes.
    """
    topo = nx.DiGraph()
    topo.add_edges_from(edges)

    total_degree = {n: topo.in_degree(n) + topo.out_degree(n) for n in topo.nodes()}

    rng = np.random.default_rng(seed)
    capacities: Dict[Tuple[str, str], float] = {}
    for u, v in edges:
        hub_score = total_degree[u] + total_degree[v]  # both endpoints' overall connectivity
        base = rng.lognormal(mean=4.3, sigma=0.5)  # right-skewed baseline
        capacity = base * (1 + 0.1 * hub_score)
        capacity = float(np.clip(round(capacity / 10) * 10, 20, 1500))
        capacities[(u, v)] = capacity

    return capacities


def build_shipping_network(
    routes_df: pd.DataFrame, manual_capacities: Dict[Tuple[str, str], float], seed: int = 42
) -> Tuple[nx.DiGraph, int, int]:
    routes_df = routes_df.dropna(subset=["origin_supplier_id", "destination_id"])
    routes_df = routes_df[routes_df["origin_supplier_id"] != routes_df["destination_id"]]
    unique_edges = list(
        routes_df[["origin_supplier_id", "destination_id"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )

    simulated = generate_synthetic_capacities(unique_edges, seed=seed)

    graph = nx.DiGraph()
    n_manual = 0
    n_simulated = 0
    for u, v in unique_edges:
        if (u, v) in manual_capacities:
            cap = manual_capacities[(u, v)]
            n_manual += 1
        else:
            cap = simulated[(u, v)]
            n_simulated += 1
        graph.add_edge(u, v, capacity=cap, source="manual" if (u, v) in manual_capacities else "simulated")

    return graph, n_manual, n_simulated


def choose_source_sink(
    graph: nx.DiGraph, routes_df: pd.DataFrame
) -> Tuple[Optional[str], Optional[str]]:
    true_sources = [n for n, d in graph.in_degree() if d == 0]
    true_sinks = [n for n, d in graph.out_degree() if d == 0]

    for s in true_sources:
        for t in true_sinks:
            if s != t and nx.has_path(graph, s, t):
                return s, t

    fallback_source = routes_df.iloc[0]["origin_supplier_id"]
    fallback_sink = routes_df.iloc[0]["destination_id"]
    if (
        fallback_source != fallback_sink
        and graph.has_node(fallback_source)
        and graph.has_node(fallback_sink)
    ):
        return fallback_source, fallback_sink

    return None, None


def analyze_flow(graph: nx.DiGraph, source: str, sink: str) -> None:
    if not nx.has_path(graph, source, sink):
        print(f"\n[error] No path exists from '{source}' to '{sink}'.")
        return

    flow_value, _ = nx.maximum_flow(graph, source, sink)
    cut_value, (reachable, unreachable) = nx.minimum_cut(graph, source, sink)

    print(f"\nMAXIMUM FLOW: {flow_value} total units of cargo can move {source} -> {sink}.")
    print(f"BOTTLENECK (Min Cut Value): {cut_value}")

    cut_edges = [(u, v) for u in reachable for v in graph[u] if v in unreachable]
    print("\nTo increase network capacity, upgrade these specific routes:")
    for u, v in cut_edges:
        cap = graph[u][v]["capacity"]
        tag = graph[u][v]["source"]
        print(f" -> Road from {u} to {v} (capacity: {cap}, {tag})")


def main() -> None:
    routes_df = fetch_shipment_routes()

    capacities_path = os.environ.get("CAPACITIES_FILE", "capacities.json")
    manual_capacities = load_manual_capacities(capacities_path)

    graph, n_manual, n_simulated = build_shipping_network(routes_df, manual_capacities)

    print("\n--- LOGISTICS ROUTING ALGORITHM ---")
    print(f"Nodes: {graph.number_of_nodes()}   Edges: {graph.number_of_edges()}")
    print(f"Capacities: {n_manual} manually entered, {n_simulated} simulated")

    source, sink = choose_source_sink(graph, routes_df)
    if source is None:
        print("\n[error] Could not find a valid source/sink pair in this network.")
        return

    print(f"\nAnalyzing Route: {source} -> {sink}")

    try:
        analyze_flow(graph, source, sink)
    except nx.NetworkXError as exc:
        print(f"\n[error] Algorithm error: {exc}")


if __name__ == "__main__":
    main()