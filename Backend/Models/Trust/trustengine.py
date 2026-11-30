from __future__ import annotations

import os
from typing import Dict, List, Optional, Tuple

import networkx as nx
import pandas as pd

try:
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False

COMPROMISED_THRESHOLD = 40.0  # Direct score below this triggers network risk propagation


def fetch_network_and_scores() -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Fetches supplier edges and Person 1's direct verification scores from MySQL,
    or falls back to the reference A-B-C / B-D-E network.
    """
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
            with engine.connect() as conn:
                edges_df = pd.read_sql(
                    text("SELECT DISTINCT origin_supplier_id, destination_id FROM shipments"),
                    con=conn,
                )
                scores_df = pd.read_sql(
                    text("SELECT supplier_id, trust_score FROM suppliers"),
                    con=conn,
                )
            engine.dispose()
            if not edges_df.empty and not scores_df.empty:
                direct_scores = {
                    str(row.supplier_id): float(row.trust_score)
                    for row in scores_df.itertuples(index=False)
                }
                return edges_df, direct_scores
            print("[warn] DB returned incomplete data; falling back to reference network.")
        except Exception as exc:
            print(f"[warn] DB fetch failed ({exc}); falling back to reference network.")

    print("[info] Using reference supplier graph (A-B-C, B-D-E) and Person 1 direct scores.")
    edges_df = pd.DataFrame(
        {
            "origin_supplier_id": ["A", "B", "B", "D"],
            "destination_id": ["B", "C", "D", "E"],
        }
    )
    direct_scores = {
        "A": 95.0,
        "B": 91.0,
        "C": 20.0,  # Counterfeit evidence from Person 1
        "D": 94.0,
        "E": 89.0,
    }
    return edges_df, direct_scores


def build_supplier_graph(edges_df: pd.DataFrame, direct_scores: Dict[str, float]) -> nx.Graph:
    """Builds an undirected relationship graph for bidirectional risk propagation."""
    df = edges_df[["origin_supplier_id", "destination_id"]].dropna()
    df = df[df["origin_supplier_id"] != df["destination_id"]].drop_duplicates()

    graph = nx.Graph()
    for row in df.itertuples(index=False):
        graph.add_edge(str(row.origin_supplier_id), str(row.destination_id))

    for node in graph.nodes:
        graph.nodes[node]["direct"] = direct_scores.get(node, 100.0)

    return graph


def propagate_trust(
    graph: nx.Graph,
    direct_weight: float = 0.75,
    decay: float = 0.55,
    max_hops: int = 4,
) -> pd.DataFrame:
    """
    Propagates risk from compromised nodes (direct < COMPROMISED_THRESHOLD) across
    the network to compute Direct, Network, and Final trust scores.
    """
    compromised = [
        n for n in graph.nodes if graph.nodes[n]["direct"] < COMPROMISED_THRESHOLD
    ]

    rows = []
    for node in sorted(graph.nodes, key=str):
        direct = graph.nodes[node]["direct"]

        if node in compromised:
            rows.append(
                {
                    "Organization": node,
                    "Direct": round(direct),
                    "Network": None,
                    "Final": round(direct),
                    "Status": "COMPROMISED",
                }
            )
            continue

        # Aggregate neighbor-propagated trust around this node
        neighbor_scores: List[float] = []
        for neighbor in graph.neighbors(node):
            n_direct = graph.nodes[neighbor]["direct"]
            if n_direct < COMPROMISED_THRESHOLD:
                # Direct exposure to a compromised organization
                neighbor_scores.append(n_direct + (100.0 - n_direct) * (1.0 - decay))
            else:
                # Check shortest hop distance from any compromised node to this neighbor
                min_hop = None
                worst_source = 100.0
                for bad in compromised:
                    if nx.has_path(graph, bad, neighbor):
                        hops = nx.shortest_path_length(graph, bad, neighbor)
                        if hops <= max_hops and (min_hop is None or hops < min_hop):
                            min_hop = hops
                            worst_source = graph.nodes[bad]["direct"]

                if min_hop is not None:
                    hop_penalty = (100.0 - worst_source) * (decay ** (min_hop + 1))
                    neighbor_scores.append(max(0.0, n_direct - hop_penalty))
                else:
                    neighbor_scores.append(n_direct)

        network_score = (
            sum(neighbor_scores) / len(neighbor_scores) if neighbor_scores else direct
        )
        final_score = direct_weight * direct + (1.0 - direct_weight) * network_score

        status = "LOW RISK" if final_score >= 85 else ("MODERATE RISK" if final_score >= 60 else "HIGH RISK")
        rows.append(
            {
                "Organization": node,
                "Direct": round(direct),
                "Network": round(network_score),
                "Final": round(final_score),
                "Status": status,
            }
        )

    return pd.DataFrame(rows)


def assess_network_risk(results_df: pd.DataFrame) -> Dict[str, object]:
    """Produces the final Network Risk summary for the Person 2 pipeline."""
    compromised = results_df[results_df["Status"] == "COMPROMISED"]["Organization"].tolist()
    at_risk = results_df[results_df["Final"] < 85]["Organization"].tolist()
    avg_final = float(results_df["Final"].mean())

    if compromised:
        overall_risk = "HIGH" if len(at_risk) >= 2 else "MEDIUM"
    else:
        overall_risk = "LOW"

    return {
        "overall_risk": overall_risk,
        "average_final_trust": round(avg_final, 2),
        "compromised_entities": compromised,
        "flagged_entities": at_risk,
        "trust_table": results_df,
    }


def run_trust_engine() -> Dict[str, object]:
    edges_df, direct_scores = fetch_network_and_scores()
    graph = build_supplier_graph(edges_df, direct_scores)
    results_df = propagate_trust(graph)
    summary = assess_network_risk(results_df)

    print("\n--- TRUST PROPAGATION ENGINE ---")
    display_df = results_df.copy()
    display_df["Network"] = display_df["Network"].apply(
        lambda x: "--" if pd.isna(x) else str(int(x))
    )
    print(display_df.to_string(index=False))

    print("\n--- NETWORK RISK VERDICT ---")
    print(f"Overall Network Risk : {summary['overall_risk']}")
    print(f"Average Final Trust  : {summary['average_final_trust']}")
    print(f"Compromised Nodes    : {', '.join(summary['compromised_entities']) or 'None'}")
    print(f"Flagged (< 85 Trust) : {', '.join(summary['flagged_entities']) or 'None'}")
    return summary


if __name__ == "__main__":
    run_trust_engine()