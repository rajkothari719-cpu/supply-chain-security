from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

import networkx as nx
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

try:
    from db_config import DatabaseManager
except ImportError:
    class DatabaseManager:  # type: ignore[no-redef]
        """Fallback SQLAlchemy connection manager when db_config is not present."""

        def __init__(self) -> None:
            user = os.environ.get("DB_USER", "root")
            password = os.environ.get("DB_PASSWORD", "ninja97")
            host = os.environ.get("DB_HOST", "localhost")
            port = os.environ.get("DB_PORT", "3306")
            name = os.environ.get("DB_NAME", "supply_chain_security_db")
            self._url = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{name}"

        @contextmanager
        def connect(self) -> Iterator[Any]:
            conn = None
            try:
                engine = create_engine(self._url, pool_pre_ping=True)
                conn = engine.connect()
                yield conn
            except Exception as exc:
                logger.warning("Database connection unavailable (%s); falling back.", exc)
                yield None
            finally:
                if conn is not None:
                    conn.close()


logger = logging.getLogger("supply_chain.relations_hasse")


@dataclass(frozen=True)
class RelationProperties:
    reflexive: bool
    irreflexive: bool
    symmetric: bool
    antisymmetric: bool
    transitive: bool

    def to_dict(self) -> Dict[str, bool]:
        return asdict(self)


@dataclass(frozen=True)
class HasseNode:
    supplier_id: str
    supplier_name: str
    tier: int
    x: int
    y: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PosetHasseReport:
    data_source: str
    total_elements: int
    raw_edge_count: int
    properties: RelationProperties
    is_valid_poset: bool
    cycles_detected: List[List[str]]
    covering_edges: List[Tuple[str, str]]
    redundant_transitive_edges: List[Tuple[str, str]]
    minimal_elements: List[str]
    maximal_elements: List[str]
    longest_chain: List[str]
    layout_nodes: List[HasseNode]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "data_source": self.data_source,
            "total_elements": self.total_elements,
            "raw_edge_count": self.raw_edge_count,
            "properties": self.properties.to_dict(),
            "is_valid_poset": self.is_valid_poset,
            "cycles_detected": self.cycles_detected,
            "covering_edges": self.covering_edges,
            "redundant_transitive_edges": self.redundant_transitive_edges,
            "minimal_elements": self.minimal_elements,
            "maximal_elements": self.maximal_elements,
            "longest_chain": self.longest_chain,
            "layout_nodes": [n.to_dict() for n in self.layout_nodes],
        }


class RelationPosetEngine:
    """
    Supply Chain Provenance Engine: Models supplier handoffs as binary relations,
    verifies Partially Ordered Set (Poset) axioms, and constructs Hasse diagrams
    via transitive reduction.
    """

    def __init__(self, db_manager: Optional[DatabaseManager] = None) -> None:
        self.db = db_manager or DatabaseManager()

    def load_network(self) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
        with self.db.connect() as conn:
            if conn is not None:
                try:
                    suppliers_df = pd.read_sql(
                        text(
                            "SELECT supplier_id, supplier_name, tier_level "
                            "FROM suppliers WHERE supplier_id IS NOT NULL"
                        ),
                        con=conn,
                    )
                    routes_df = pd.read_sql(
                        text(
                            "SELECT DISTINCT start_node, end_node "
                            "FROM logistics_routes "
                            "WHERE start_node IS NOT NULL AND end_node IS NOT NULL"
                        ),
                        con=conn,
                    )
                    if not suppliers_df.empty and not routes_df.empty:
                        return suppliers_df, routes_df, "mysql_supply_chain_db"

                    logger.warning("Database returned empty supplier/route tables; using reference network.")
                except SQLAlchemyError as exc:
                    logger.error("Database relation query failed: %s", exc)

        # Reference supply chain poset (includes transitive shortcut M1 -> W1)
        suppliers_df = pd.DataFrame(
            [
                {"supplier_id": "M1", "supplier_name": "Apex Semiconductor Foundry", "tier_level": 0},
                {"supplier_id": "M2", "supplier_name": "Bharat Raw Materials Ltd", "tier_level": 0},
                {"supplier_id": "D1", "supplier_name": "Metro Regional Distributors", "tier_level": 1},
                {"supplier_id": "D2", "supplier_name": "Rapid Freight Transit", "tier_level": 1},
                {"supplier_id": "W1", "supplier_name": "Pune Central Warehouse", "tier_level": 2},
                {"supplier_id": "R1", "supplier_name": "Mumbai Retail Hub", "tier_level": 3},
            ]
        )
        routes_df = pd.DataFrame(
            [
                {"start_node": "M1", "end_node": "D1"},
                {"start_node": "M1", "end_node": "D2"},
                {"start_node": "M2", "end_node": "D1"},
                {"start_node": "D1", "end_node": "W1"},
                {"start_node": "D2", "end_node": "W1"},
                {"start_node": "W1", "end_node": "R1"},
                {"start_node": "M1", "end_node": "W1"},  # Redundant transitive edge stripped in Hasse
            ]
        )
        return suppliers_df, routes_df, "reference_topology"

    @staticmethod
    def evaluate_properties(elements: Set[str], edges: List[Tuple[str, str]]) -> RelationProperties:
        pair_set = set(edges)
        succ: Dict[str, Set[str]] = {e: set() for e in elements}
        for u, v in pair_set:
            if u in succ:
                succ[u].add(v)

        is_reflexive = all(a in succ[a] for a in elements)
        is_irreflexive = all(a not in succ[a] for a in elements)
        is_symmetric = all(a in succ.get(b, set()) for a, b in pair_set if a != b)
        is_antisymmetric = all(a not in succ.get(b, set()) for a, b in pair_set if a != b)
        is_transitive = all(
            c in succ[a] for a in elements for b in succ[a] for c in succ.get(b, set())
        )

        return RelationProperties(
            reflexive=is_reflexive,
            irreflexive=is_irreflexive,
            symmetric=is_symmetric,
            antisymmetric=is_antisymmetric,
            transitive=is_transitive,
        )

    @staticmethod
    def compute_layout_nodes(suppliers_df: pd.DataFrame) -> List[HasseNode]:
        tier_buckets: Dict[int, List[Any]] = {}
        for row in suppliers_df.itertuples(index=False):
            tier = int(row.tier_level) if pd.notnull(row.tier_level) else 0
            tier_buckets.setdefault(tier, []).append(row)

        layout: List[HasseNode] = []
        for tier, rows in sorted(tier_buckets.items()):
            count = len(rows)
            for idx, row in enumerate(rows):
                x = int(110 + tier * 185)
                y = int(85 + (idx + 0.5) * (200 / max(count, 1)))
                layout.append(
                    HasseNode(
                        supplier_id=str(row.supplier_id),
                        supplier_name=str(row.supplier_name),
                        tier=tier,
                        x=x,
                        y=y,
                    )
                )
        return layout

    def analyze(
        self,
        suppliers_df: pd.DataFrame,
        routes_df: pd.DataFrame,
        data_source: str = "unknown",
    ) -> PosetHasseReport:
        edges = [
            (str(r.start_node), str(r.end_node))
            for r in routes_df.dropna(subset=["start_node", "end_node"]).itertuples(index=False)
        ]

        graph = nx.DiGraph()
        for row in suppliers_df.itertuples(index=False):
            graph.add_node(str(row.supplier_id))
        graph.add_edges_from(edges)

        elements = set(graph.nodes())
        props = self.evaluate_properties(elements, edges)

        cycles = [
            sorted(list(comp))
            for comp in nx.strongly_connected_components(graph)
            if len(comp) > 1
        ]
        is_poset = len(cycles) == 0

        dag = nx.DiGraph(graph)
        dag.remove_edges_from(list(nx.selfloop_edges(dag)))

        if is_poset and dag.number_of_nodes() > 0:
            hasse = nx.transitive_reduction(dag)
            covering_edges = sorted(list(hasse.edges()))
            redundant_edges = sorted([e for e in dag.edges() if not hasse.has_edge(*e)])
            minimal = sorted([n for n in hasse.nodes() if hasse.in_degree(n) == 0])
            maximal = sorted([n for n in hasse.nodes() if hasse.out_degree(n) == 0])
            longest_chain = list(nx.dag_longest_path(hasse))
        else:
            covering_edges = sorted(list(dag.edges()))
            redundant_edges = []
            minimal, maximal, longest_chain = [], [], []

        return PosetHasseReport(
            data_source=data_source,
            total_elements=len(elements),
            raw_edge_count=len(edges),
            properties=props,
            is_valid_poset=is_poset,
            cycles_detected=cycles,
            covering_edges=covering_edges,
            redundant_transitive_edges=redundant_edges,
            minimal_elements=minimal,
            maximal_elements=maximal,
            longest_chain=longest_chain,
            layout_nodes=self.compute_layout_nodes(suppliers_df),
        )

    def validate_candidate_edge(
        self,
        suppliers_df: pd.DataFrame,
        routes_df: pd.DataFrame,
        from_node: str,
        to_node: str,
    ) -> Dict[str, Any]:
        edges = [
            (str(r.start_node), str(r.end_node))
            for r in routes_df.dropna(subset=["start_node", "end_node"]).itertuples(index=False)
        ]
        test_graph = nx.DiGraph()
        test_graph.add_edges_from(edges)
        test_graph.add_edge(from_node, to_node)

        creates_cycle = not nx.is_directed_acyclic_graph(test_graph)
        tier_map = {
            str(r.supplier_id): int(r.tier_level)
            for r in suppliers_df.itertuples(index=False)
            if pd.notnull(r.tier_level)
        }
        u_tier = tier_map.get(from_node)
        v_tier = tier_map.get(to_node)
        tier_valid = True if (u_tier is None or v_tier is None) else (u_tier < v_tier)
        valid = (not creates_cycle) and tier_valid

        violation = None
        if creates_cycle:
            violation = "Cycle Violation: Breaches antisymmetry in supplier partial order."
        elif not tier_valid:
            violation = f"Reverse-Tier Violation: Cannot route from Tier {u_tier} to Tier {v_tier}."

        return {
            "from": from_node,
            "to": to_node,
            "valid_downstream": valid,
            "violation": violation,
        }

    def run(self) -> PosetHasseReport:
        suppliers_df, routes_df, data_source = self.load_network()
        return self.analyze(suppliers_df, routes_df, data_source=data_source)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
    engine = RelationPosetEngine()
    report = engine.run()

    print("\n--- RELATIONS & HASSE DIAGRAM ENGINE ---")
    print(f"Data Source           : {report.data_source}")
    print(f"Elements / Raw Edges  : {report.total_elements} nodes / {report.raw_edge_count} edges")
    print(f"Poset Verified (DAG)  : {report.is_valid_poset}")
    print(f"Relation Properties   : {report.properties.to_dict()}")
    print(f"Minimal (Origin) Nodes: {report.minimal_elements}")
    print(f"Maximal (Retail) Nodes: {report.maximal_elements}")
    print(f"Longest Supply Chain  : {' -> '.join(report.longest_chain)}")
    print(f"Stripped Redundant    : {report.redundant_transitive_edges}")

    print("\nHasse Covering Relations:")
    for u, v in report.covering_edges:
        print(f"  {u} -> {v}")
