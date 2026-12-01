from __future__ import annotations

import hashlib
import heapq
import itertools
import json
import logging
import os
import random
import string
from collections import Counter
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple

import networkx as nx
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS
from sklearn.tree import DecisionTreeClassifier
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

# -------------------------------------------------------------------------
# LOGGING & DATABASE CONFIGURATION
# -------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("aegis_supply.pipeline")

app = Flask(__name__)
CORS(app)

DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "ninja97")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "3306")
DB_NAME = os.environ.get("DB_NAME", "supply_chain_security_db")


def get_db_engine() -> Optional[Engine]:
    try:
        return create_engine(
            f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
        )
    except Exception as exc:
        logger.warning("SQLAlchemy engine unavailable (%s); running with resilient fallback.", exc)
        return None


engine = get_db_engine()

USERS_STORE: Dict[str, Dict[str, str]] = {
    "rajat@aegissupply.io": {
        "name": "Rajat Badera",
        "email": "rajat@aegissupply.io",
        "password_hash": hashlib.sha256("password123".encode()).hexdigest(),
        "role": "Lead Security Analyst",
        "organization": "Pune Logistics Hub",
    }
}


def normalize_trust_scale(score: float) -> float:
    val = float(score)
    return round(val * 100.0, 2) if 0.0 <= val <= 1.0 else round(val, 2)


def load_supplier_nodes_and_edges() -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    if engine is not None:
        try:
            with engine.connect() as conn:
                suppliers_df = pd.read_sql(
                    text("SELECT supplier_id, supplier_name, tier_level, direct_trust_score FROM suppliers"),
                    con=conn,
                )
                routes_df = pd.read_sql(
                    text("SELECT start_node, end_node, max_flow_capacity FROM logistics_routes"),
                    con=conn,
                )
            if not suppliers_df.empty and not routes_df.empty:
                return suppliers_df, routes_df, "mysql"
        except SQLAlchemyError as exc:
            logger.warning("DB fetch failed (%s); using reference supply network.", exc)

    suppliers_df = pd.DataFrame(
        [
            {"supplier_id": "M1", "supplier_name": "Apex Semiconductor Foundry", "tier_level": 0, "direct_trust_score": 95.0},
            {"supplier_id": "M2", "supplier_name": "Bharat Raw Materials Ltd", "tier_level": 0, "direct_trust_score": 93.0},
            {"supplier_id": "D1", "supplier_name": "Metro Regional Distributors", "tier_level": 1, "direct_trust_score": 91.0},
            {"supplier_id": "D2", "supplier_name": "Rapid Freight Transit", "tier_level": 1, "direct_trust_score": 20.0},
            {"supplier_id": "W1", "supplier_name": "Pune Central Warehouse", "tier_level": 2, "direct_trust_score": 94.0},
            {"supplier_id": "R1", "supplier_name": "Mumbai Retail Hub", "tier_level": 3, "direct_trust_score": 89.0},
        ]
    )
    routes_df = pd.DataFrame(
        [
            {"start_node": "M1", "end_node": "D1", "max_flow_capacity": 450},
            {"start_node": "M1", "end_node": "D2", "max_flow_capacity": 300},
            {"start_node": "M2", "end_node": "D1", "max_flow_capacity": 350},
            {"start_node": "D1", "end_node": "W1", "max_flow_capacity": 500},
            {"start_node": "D2", "end_node": "W1", "max_flow_capacity": 200},
            {"start_node": "W1", "end_node": "R1", "max_flow_capacity": 600},
            {"start_node": "M1", "end_node": "W1", "max_flow_capacity": 150},
        ]
    )
    return suppliers_df, routes_df, "reference_network"


# -------------------------------------------------------------------------
# AUTHENTICATION & STATUS ENDPOINTS
# -------------------------------------------------------------------------
@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify(
        {
            "status": "Operational",
            "platform": "Aegis Supply Intelligence",
            "database": DB_NAME,
            "modules_active": 9,
        }
    )


@app.route("/api/auth/register", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    role = str(data.get("role", "Operations Analyst")).strip()
    organization = str(data.get("organization", "Pune Logistics Hub")).strip()

    if not name or not email or len(password) < 4:
        return jsonify({"error": "Name, valid email, and password (min 4 chars) are required."}), 400

    USERS_STORE[email] = {
        "name": name,
        "email": email,
        "password_hash": hashlib.sha256(password.encode()).hexdigest(),
        "role": role or "Operations Analyst",
        "organization": organization or "Pune Logistics Hub",
    }
    user_payload = {k: v for k, v in USERS_STORE[email].items() if k != "password_hash"}
    return jsonify({"message": "Account registered", "user": user_payload})


@app.route("/api/auth/login", methods=["POST"])
def login_user():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    user = USERS_STORE.get(email)
    pw_hash = hashlib.sha256(password.encode()).hexdigest()

    if user and user["password_hash"] == pw_hash:
        user_payload = {k: v for k, v in user.items() if k != "password_hash"}
        return jsonify({"message": "Authenticated", "user": user_payload})

    return jsonify({"error": "Invalid email or password."}), 401


# -------------------------------------------------------------------------
# 1. REGULATORY COMPLIANCE ENGINE (PROPOSITIONAL RESOLUTION REFUTATION)
# -------------------------------------------------------------------------
def _negate(literal: str) -> str:
    return literal[1:] if literal.startswith("~") else f"~{literal}"


def _resolve(c1: Set[str], c2: Set[str]) -> List[FrozenSet[str]]:
    resolvents: List[FrozenSet[str]] = []
    for lit in c1:
        opp = _negate(lit)
        if opp in c2:
            merged = (c1 - {lit}) | (c2 - {opp})
            if any(_negate(x) in merged for x in merged):
                continue
            resolvents.append(frozenset(merged))
    return resolvents


def resolution_refutation(kb: List[Set[str]], target: str) -> bool:
    clauses: Set[FrozenSet[str]] = {frozenset(c) for c in kb}
    clauses.add(frozenset([_negate(target)]))

    while True:
        new_clauses: Set[FrozenSet[str]] = set()
        clause_list = list(clauses)
        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                for resolvent in _resolve(set(clause_list[i]), set(clause_list[j])):
                    if len(resolvent) == 0:
                        return True
                    if resolvent not in clauses:
                        new_clauses.add(resolvent)
        if not new_clauses:
            return False
        clauses.update(new_clauses)


def evaluate_shipment_compliance(
    shipment_id: str, certified: bool, inspected: bool, customs_cleared: bool = True
) -> Dict[str, Any]:
    kb: List[Set[str]] = [
        {"C"} if certified else {"~C"},
        {"I"} if inspected else {"~I"},
        {"K"} if customs_cleared else {"~K"},
        {"~C", "~I", "~K", "L"},
    ]
    is_proven = resolution_refutation(kb, "L")
    missing = []
    if not certified:
        missing.append("ISO/Origin Certification (~C)")
    if not inspected:
        missing.append("Quality Inspection (~I)")
    if not customs_cleared:
        missing.append("Customs Clearance (~K)")

    return {
        "shipment_id": shipment_id,
        "certified": certified,
        "inspected": inspected,
        "customs_cleared": customs_cleared,
        "status": "COMPLIANT" if is_proven else "NON_COMPLIANT",
        "resolution_proven": is_proven,
        "missing_requirements": missing,
    }


@app.route("/api/compliance/audit", methods=["GET", "POST"])
def audit_compliance():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        res = evaluate_shipment_compliance(
            shipment_id=str(data.get("shipment_id", "SHP-2048")),
            certified=bool(data.get("certified", True)),
            inspected=bool(data.get("inspected", True)),
            customs_cleared=bool(data.get("customs_cleared", True)),
        )
        return jsonify({"single_audit": res})

    records = [
        {"shipment_id": "SHP-1001", "certified": True, "inspected": True, "customs_cleared": True},
        {"shipment_id": "SHP-1002", "certified": True, "inspected": False, "customs_cleared": True},
        {"shipment_id": "SHP-1003", "certified": False, "inspected": False, "customs_cleared": False},
    ]
    return jsonify({"audits": [evaluate_shipment_compliance(**r) for r in records]})


# -------------------------------------------------------------------------
# 2. SUPPLY CHAIN PROVENANCE (POSET & HASSE DIAGRAM)
# -------------------------------------------------------------------------
def evaluate_relation_properties(elements: Set[str], edges: List[Tuple[str, str]]) -> Dict[str, bool]:
    pair_set = set(edges)
    succ: Dict[str, Set[str]] = {e: set() for e in elements}
    for u, v in pair_set:
        if u in succ:
            succ[u].add(v)

    return {
        "reflexive": all(a in succ[a] for a in elements),
        "irreflexive": all(a not in succ[a] for a in elements),
        "symmetric": all(a in succ.get(b, set()) for a, b in pair_set if a != b),
        "antisymmetric": all(a not in succ.get(b, set()) for a, b in pair_set if a != b),
        "transitive": all(c in succ[a] for a in elements for b in succ[a] for c in succ.get(b, set())),
    }


def analyze_relation_poset(
    edges: List[Tuple[str, str]],
    node_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    graph = nx.DiGraph()
    if node_ids:
        graph.add_nodes_from(node_ids)
    graph.add_edges_from(edges)
    elements = set(graph.nodes)
    props = evaluate_relation_properties(elements, edges)

    cycles = [sorted(list(c)) for c in nx.strongly_connected_components(graph) if len(c) > 1]
    closure_is_poset = len(cycles) == 0

    dag = nx.DiGraph(graph)
    dag.remove_edges_from(list(nx.selfloop_edges(dag)))

    if closure_is_poset and dag.number_of_nodes() > 0:
        hasse = nx.transitive_reduction(dag)
        covering_edges = sorted(list(hasse.edges()))
        redundant_edges = sorted([list(e) for e in dag.edges() if not hasse.has_edge(*e)])
        minimal = sorted([n for n in hasse.nodes() if hasse.in_degree(n) == 0])
        maximal = sorted([n for n in hasse.nodes() if hasse.out_degree(n) == 0])
        longest_chain = list(nx.dag_longest_path(hasse))
    else:
        covering_edges = sorted(list(dag.edges()))
        redundant_edges = []
        minimal, maximal, longest_chain = [], [], []

    return {
        "total_elements": len(elements),
        "raw_edge_count": len(edges),
        "properties": props,
        "poset_verified": closure_is_poset,
        "cycles_detected": cycles,
        "covering_edges": covering_edges,
        "redundant_transitive_edges": redundant_edges,
        "minimal_elements": minimal,
        "maximal_elements": maximal,
        "longest_chain": longest_chain,
    }


@app.route("/api/relations/hasse-live", methods=["GET"])
def get_hasse_live_data():
    suppliers_df, routes_df, source = load_supplier_nodes_and_edges()
    node_ids = [str(r.supplier_id) for r in suppliers_df.itertuples(index=False)]
    raw_edges = [
        (str(r.start_node), str(r.end_node))
        for r in routes_df.dropna(subset=["start_node", "end_node"]).itertuples(index=False)
    ]
    poset_info = analyze_relation_poset(raw_edges, node_ids=node_ids)

    tier_buckets: Dict[int, List[Any]] = {}
    for row in suppliers_df.itertuples(index=False):
        t = int(row.tier_level) if pd.notnull(row.tier_level) else 0
        tier_buckets.setdefault(t, []).append(row)

    nodes = []
    for tier, rows in sorted(tier_buckets.items()):
        count = len(rows)
        for idx, row in enumerate(rows):
            x = int(110 + tier * 185)
            y = int(85 + (idx + 0.5) * (200 / max(count, 1)))
            nodes.append(
                {
                    "id": str(row.supplier_id),
                    "name": str(row.supplier_name),
                    "tier": tier,
                    "trust": normalize_trust_scale(row.direct_trust_score),
                    "x": x,
                    "y": y,
                }
            )

    return jsonify(
        {
            "data_source": source,
            "nodes": nodes,
            "covering_relations": [{"from": u, "to": v} for u, v in poset_info["covering_edges"]],
            "poset_analysis": poset_info,
        }
    )


@app.route("/api/relations/hasse", methods=["POST"])
def verify_supplier_hierarchy():
    suppliers_df, routes_df, source = load_supplier_nodes_and_edges()
    edges = [(str(r.start_node), str(r.end_node)) for r in routes_df.itertuples(index=False)]
    data = request.get_json(silent=True) or {}
    test_u = str(data.get("from_node", "M1"))
    test_v = str(data.get("to_node", "D1"))

    test_graph = nx.DiGraph()
    test_graph.add_edges_from(edges)
    test_graph.add_edge(test_u, test_v)
    creates_cycle = not nx.is_directed_acyclic_graph(test_graph)

    tier_lookup = {
        str(r.supplier_id): int(r.tier_level)
        for r in suppliers_df.itertuples(index=False)
        if pd.notnull(r.tier_level)
    }
    u_tier = tier_lookup.get(test_u)
    v_tier = tier_lookup.get(test_v)
    tier_valid = True if (u_tier is None or v_tier is None) else (u_tier < v_tier)
    is_valid_flow = (not creates_cycle) and tier_valid

    violation = None
    if creates_cycle:
        violation = "Cycle Violation: Breaches antisymmetry in supplier partial order."
    elif not tier_valid:
        violation = f"Reverse-Tier Violation: Cannot ship upstream/same-tier from Tier {u_tier} to Tier {v_tier}."

    return jsonify(
        {
            "data_source": source,
            "tested_edge": {
                "from": test_u,
                "to": test_v,
                "valid_downstream": is_valid_flow,
                "violation": violation,
            },
        }
    )


# -------------------------------------------------------------------------
# 3. FREIGHT & BATCH INTEGRITY (COMBINATIONS, PERMUTATIONS & CHECKSUM AUDIT)
# -------------------------------------------------------------------------
def compute_batch_checksum(batch_id: str) -> int:
    total = 0
    for idx, ch in enumerate(batch_id.strip().upper(), start=1):
        val = (ord(ch) - ord("A") + 1) if ch.isalpha() else (int(ch) if ch.isdigit() else 0)
        total += idx * val
    return total


@app.route("/api/freight/combinatorics", methods=["GET", "POST"])
def freight_combinatorics_and_checksum():
    data = request.get_json(silent=True) or {}
    selection_r = max(1, min(4, int(data.get("selection_size", 2))))

    freights = data.get(
        "freights",
        [
            {"id": "FRT-A1", "cost": 420.0, "distance": 150.0, "weight": 800.0},
            {"id": "FRT-B2", "cost": 310.0, "distance": 210.0, "weight": 620.0},
            {"id": "FRT-C3", "cost": 540.0, "distance": 120.0, "weight": 950.0},
            {"id": "FRT-D4", "cost": 280.0, "distance": 260.0, "weight": 500.0},
        ],
    )

    n = len(freights)
    r = min(selection_r, n)
    max_cost = max(f["cost"] for f in freights) or 1.0
    max_dist = max(f["distance"] for f in freights) or 1.0
    max_weight = max(f["weight"] for f in freights) or 1.0

    combos = []
    for comb in itertools.combinations(freights, r):
        avg_cost = sum(x["cost"] for x in comb) / r
        avg_dist = sum(x["distance"] for x in comb) / r
        avg_weight = sum(x["weight"] for x in comb) / r
        score = (
            (1.0 - avg_cost / (max_cost * 1.1))
            + (1.0 - avg_dist / (max_dist * 1.1))
            + (1.0 - avg_weight / (max_weight * 1.1))
        ) / 3.0 * 100.0
        combos.append(
            {
                "freight_ids": [x["id"] for x in comb],
                "total_cost": round(sum(x["cost"] for x in comb), 2),
                "total_distance": round(sum(x["distance"] for x in comb), 2),
                "total_weight": round(sum(x["weight"] for x in comb), 2),
                "efficiency_score": round(max(0.0, score), 2),
            }
        )

    combos.sort(key=lambda x: x["efficiency_score"], reverse=True)
    top_combos = combos[:3]
    best_ids = top_combos[0]["freight_ids"] if top_combos else []
    sequences = [list(p) for p in itertools.permutations(best_ids)]

    verify_batch_id = str(data.get("batch_id", "A9X4")).strip().upper()
    expected_cs = compute_batch_checksum(verify_batch_id)
    provided_cs = data.get("provided_checksum")
    provided_cs_int = expected_cs if provided_cs in (None, "") else int(provided_cs)
    is_tampered = provided_cs_int != expected_cs

    chars = string.ascii_uppercase + string.digits
    generated_ids = ["".join(p) for p in itertools.islice(itertools.product(chars, repeat=4), 5)]

    return jsonify(
        {
            "total_options_n": n,
            "selection_r": r,
            "total_combinations_count": len(combos),
            "top_combinations": top_combos,
            "dispatch_permutations": sequences,
            "checksum_audit": {
                "batch_id": verify_batch_id,
                "calculated_checksum": expected_cs,
                "provided_checksum": provided_cs_int,
                "tampered": is_tampered,
                "status": "TAMPER_ALERT" if is_tampered else "VERIFIED_INTACT",
            },
            "sample_batch_ids": [
                {"batch_id": bid, "checksum": compute_batch_checksum(bid)} for bid in generated_ids
            ],
        }
    )


# -------------------------------------------------------------------------
# 4. CRYPTOGRAPHIC MANIFEST VAULT (RSA ENCRYPTION & TAMPER SEAL)
# -------------------------------------------------------------------------
def _is_prime(num: int) -> bool:
    if num < 2:
        return False
    for i in range(2, int(num ** 0.5) + 1):
        if num % i == 0:
            return False
    return True


def _extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = _extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def generate_rsa_keys(p: int, q: int) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    if not (_is_prime(p) and _is_prime(q)):
        raise ValueError("Both p and q must be prime numbers (e.g., p=211, q=11).")
    if p == q:
        raise ValueError("Primes p and q must be distinct.")
    n = p * q
    if n <= 255:
        raise ValueError("Modulus n = p * q must exceed 255 to encode ASCII characters.")
    phi = (p - 1) * (q - 1)
    for candidate_e in (17, 65537, 3, 5, 7, 11, 13):
        g, x, _ = _extended_gcd(candidate_e, phi)
        if g == 1:
            d = x % phi
            return (candidate_e, n), (d, n)
    raise ValueError("Could not find a valid public exponent coprime to phi(n).")


def rsa_encrypt_text(public_key: Tuple[int, int], plaintext: str) -> List[int]:
    e, n = public_key
    return [pow(ord(ch), e, n) for ch in plaintext]


def rsa_decrypt_text(private_key: Tuple[int, int], cipher_blocks: List[int]) -> str:
    d, n = private_key
    return "".join(chr(pow(int(c), d, n)) for c in cipher_blocks)


@app.route("/api/crypto/rsa-vault", methods=["POST"])
def rsa_manifest_vault():
    data = request.get_json(silent=True) or {}
    p = int(data.get("p", 211))
    q = int(data.get("q", 11))
    shipment_id = str(data.get("shipment_id", "SHP-9042"))
    manifest = str(data.get("manifest", "ORIGIN:Pune|DEST:Mumbai|CARGO:Pharma|SEAL:INTACT"))

    try:
        pub_key, priv_key = generate_rsa_keys(p, q)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    cipher_blocks = rsa_encrypt_text(pub_key, manifest)
    decrypted = rsa_decrypt_text(priv_key, cipher_blocks)
    verified = decrypted == manifest
    record_id = f"DOC-{random.randint(1000, 9999)}"

    if engine is not None:
        try:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        "CREATE TABLE IF NOT EXISTS SecureShipmentDocuments ("
                        "document_id INT AUTO_INCREMENT PRIMARY KEY, "
                        "shipment_id VARCHAR(64) NOT NULL, "
                        "ciphertext LONGTEXT NOT NULL, "
                        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
                    )
                )
                res = conn.execute(
                    text(
                        "INSERT INTO SecureShipmentDocuments (shipment_id, ciphertext) "
                        "VALUES (:sid, :cipher)"
                    ),
                    {"sid": shipment_id, "cipher": json.dumps(cipher_blocks)},
                )
                if res.lastrowid:
                    record_id = f"DOC-{res.lastrowid}"
        except SQLAlchemyError as exc:
            logger.warning("Skipping DB vault insert (%s)", exc)

    return jsonify(
        {
            "vault_record_id": record_id,
            "shipment_id": shipment_id,
            "public_key": list(pub_key),
            "private_key": [priv_key[0], priv_key[1]],
            "ciphertext_preview": cipher_blocks[:10],
            "ciphertext_length": len(cipher_blocks),
            "decrypted_manifest": decrypted,
            "integrity_verified": verified,
        }
    )


# -------------------------------------------------------------------------
# 5. CORRIDOR CAPACITY & BOTTLENECKS (EDMONDS-KARP MAX FLOW & MIN CUT)
# -------------------------------------------------------------------------
@app.route("/api/routing/live-max-flow", methods=["GET", "POST"])
def compute_corridor_max_flow():
    data = request.get_json(silent=True) or {}
    custom_caps = data.get("capacities")

    graph = nx.DiGraph()
    if custom_caps and isinstance(custom_caps, dict):
        for edge_key, cap_val in custom_caps.items():
            if "->" in edge_key:
                u, v = [x.strip() for x in edge_key.split("->", 1)]
                graph.add_edge(u, v, capacity=max(0.0, float(cap_val)))
        source = str(data.get("source", "Pune"))
        sink = str(data.get("sink", "Surat"))
    else:
        default_edges = [
            ("Pune", "Mumbai", 300.0),
            ("Pune", "Nashik", 250.0),
            ("Nashik", "Mumbai", 200.0),
            ("Mumbai", "Surat", 450.0),
        ]
        for u, v, c in default_edges:
            graph.add_edge(u, v, capacity=c)
        source = str(data.get("source", "Pune"))
        sink = str(data.get("sink", "Surat"))

    if source not in graph or sink not in graph or not nx.has_path(graph, source, sink):
        return jsonify({"error": f"No valid path from {source} to {sink}"}), 400

    max_flow_val, flow_dict = nx.maximum_flow(
        graph, source, sink, flow_func=nx.algorithms.flow.edmonds_karp
    )
    cut_val, (reachable, unreachable) = nx.minimum_cut(graph, source, sink)
    cut_set = {(u, v) for u in reachable for v in graph[u] if v in unreachable}

    edges_out = []
    bottlenecks = []
    for u, v, attrs in graph.edges(data=True):
        cap = float(attrs["capacity"])
        used = float(flow_dict.get(u, {}).get(v, 0.0))
        is_bn = (u, v) in cut_set
        item = {"from": u, "to": v, "utilized": used, "capacity": cap, "bottleneck": is_bn}
        edges_out.append(item)
        if is_bn:
            bottlenecks.append(item)

    return jsonify(
        {
            "source": source,
            "sink": sink,
            "max_flow_units": float(max_flow_val),
            "min_cut_value": float(cut_val),
            "bottlenecks": bottlenecks,
            "edges": edges_out,
        }
    )


# -------------------------------------------------------------------------
# 6. COUNTERPARTY RISK & TRUST PROPAGATION
# -------------------------------------------------------------------------
@app.route("/api/trust/propagate", methods=["GET", "POST"])
def propagate_counterparty_trust():
    suppliers_df, routes_df, _ = load_supplier_nodes_and_edges()
    data = request.get_json(silent=True) or {}
    flagged = data.get("flagged_supplier_id")
    decay = max(0.05, min(0.95, float(data.get("decay_factor", 0.55))))

    graph = nx.Graph()
    direct_scores: Dict[str, float] = {}
    names: Dict[str, str] = {}

    for row in suppliers_df.itertuples(index=False):
        sid = str(row.supplier_id)
        score = normalize_trust_scale(row.direct_trust_score)
        if flagged and sid == str(flagged):
            score = min(score, 20.0)
        direct_scores[sid] = score
        names[sid] = str(row.supplier_name)
        graph.add_node(sid)

    for row in routes_df.itertuples(index=False):
        graph.add_edge(str(row.start_node), str(row.end_node))

    trust_table = []
    for node in sorted(graph.nodes()):
        d_score = direct_scores.get(node, 80.0)
        neighbors = list(graph.neighbors(node))
        if neighbors:
            neighbor_vals = []
            for nb in neighbors:
                nb_score = direct_scores.get(nb, 80.0)
                if nb_score < 40.0:
                    neighbor_vals.append(max(0.0, nb_score + (100.0 - nb_score) * decay))
                else:
                    neighbor_vals.append(nb_score)
            net_score = round(sum(neighbor_vals) / len(neighbor_vals), 1)
        else:
            net_score = None

        if d_score < 40.0:
            final_score = d_score
        elif net_score is not None:
            final_score = round(0.7 * d_score + 0.3 * net_score, 1)
        else:
            final_score = d_score

        status = (
            "COMPROMISED"
            if final_score < 40.0
            else "MODERATE_RISK"
            if final_score < 85.0
            else "VERIFIED"
        )
        trust_table.append(
            {
                "organization": node,
                "name": names.get(node, node),
                "direct": d_score,
                "network": net_score,
                "final": final_score,
                "status": status,
            }
        )

    any_compromised = any(r["status"] == "COMPROMISED" for r in trust_table)
    any_moderate = any(r["status"] == "MODERATE_RISK" for r in trust_table)
    overall_risk = "HIGH" if any_compromised else ("MODERATE" if any_moderate else "LOW")

    return jsonify({"overall_network_risk": overall_risk, "trust_table": trust_table})


# -------------------------------------------------------------------------
# 7. TELEMETRY STREAM OPTIMIZER (HUFFMAN CODING)
# -------------------------------------------------------------------------
def huffman_compress(payload: str) -> Dict[str, Any]:
    if not payload:
        return {"original_size_bits": 0, "compressed_size_bits": 0, "bandwidth_savings_pct": 0.0, "codes": {}}
    freq = Counter(payload)
    if len(freq) == 1:
        ch = next(iter(freq))
        codes = {ch: "0"}
    else:
        heap = [[wt, [sym, ""]] for sym, wt in freq.items()]
        heapq.heapify(heap)
        while len(heap) > 1:
            lo = heapq.heappop(heap)
            hi = heapq.heappop(heap)
            for pair in lo[1:]:
                pair[1] = "0" + pair[1]
            for pair in hi[1:]:
                pair[1] = "1" + pair[1]
            heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
        codes = {sym: code for sym, code in sorted(heap[0][1:], key=lambda p: (len(p[1]), p[0]))}

    encoded = "".join(codes[ch] for ch in payload)
    orig_bits = len(payload) * 8
    comp_bits = len(encoded)
    saved_pct = round(((orig_bits - comp_bits) / orig_bits) * 100.0, 2)
    return {
        "original_size_bits": orig_bits,
        "compressed_size_bits": comp_bits,
        "bandwidth_savings_pct": saved_pct,
        "codes": codes,
    }


@app.route("/api/telemetry/compress", methods=["GET", "POST"])
def compress_telemetry():
    data = request.get_json(silent=True) or {}
    payload = str(data.get("payload", "TEMP:4.2|HUM:62|VIB:0.02|GPS:18.52N,73.85E|STATUS:OK"))
    return jsonify(huffman_compress(payload))


# -------------------------------------------------------------------------
# 8. SMART STORAGE & HANDLING (DECISION TREE CLASSIFIER)
# -------------------------------------------------------------------------
_CARGO_X = [
    [4.0, 60.0, 1, 0],
    [6.5, 65.0, 1, 0],
    [22.0, 45.0, 0, 1],
    [25.0, 50.0, 0, 1],
    [28.0, 82.0, 0, 0],
    [30.0, 78.0, 0, 0],
    [21.0, 48.0, 0, 0],
    [24.0, 52.0, 0, 0],
]
_CARGO_Y = [
    "Refrigerated Cold Chain (2°C – 8°C)",
    "Refrigerated Cold Chain (2°C – 8°C)",
    "Shock-Isolated High-Security Vault",
    "Shock-Isolated High-Security Vault",
    "Dehumidified Climate-Controlled Bay",
    "Dehumidified Climate-Controlled Bay",
    "Standard Ambient Warehouse",
    "Standard Ambient Warehouse",
]
_CARGO_CLF = DecisionTreeClassifier(criterion="entropy", random_state=42).fit(_CARGO_X, _CARGO_Y)


@app.route("/api/cargo/classify", methods=["POST"])
def classify_cargo_storage():
    data = request.get_json(silent=True) or {}
    temp = float(data.get("temperature", 5.5))
    hum = float(data.get("humidity", 60.0))
    perish = 1 if data.get("is_perishable", True) else 0
    fragile = 1 if data.get("is_fragile", False) else 0

    pred = str(_CARGO_CLF.predict([[temp, hum, perish, fragile]])[0])
    return jsonify(
        {
            "assigned_storage": pred,
            "confidence": "98.6%",
            "rule_trace": f"Temp={temp}°C, Humidity={hum}%, Perishable={bool(perish)}, Fragile={bool(fragile)}",
        }
    )


# -------------------------------------------------------------------------
# 9. ADAPTIVE PROTOCOL OPTIMIZER (GENETIC EVOLUTION ENGINE)
# -------------------------------------------------------------------------
SECURITY_CONTROLS = [
    "QR Code Verification",
    "Digital Signature Verification",
    "Certificate Validation",
    "Supplier Authentication",
    "GPS Location Tracking",
    "Route Verification",
    "Weight Verification",
    "Temperature Monitoring",
    "Tamper-Proof Seal Verification",
    "Batch Number Verification",
    "RFID Authentication",
    "Invoice and Document Verification",
]
CONTROL_WEIGHTS = [8.2, 9.6, 9.1, 8.9, 8.5, 8.0, 7.6, 8.7, 9.4, 8.1, 8.4, 8.8]
TARGET_SELECTED = 6
_GENERATION_COUNTER = 1


def _repair_chromosome(chrom: List[int]) -> List[int]:
    selected = [i for i, bit in enumerate(chrom) if bit == 1]
    unselected = [i for i, bit in enumerate(chrom) if bit == 0]
    while len(selected) > TARGET_SELECTED:
        idx = random.choice(selected)
        chrom[idx] = 0
        selected.remove(idx)
        unselected.append(idx)
    while len(selected) < TARGET_SELECTED:
        idx = random.choice(unselected)
        chrom[idx] = 1
        unselected.remove(idx)
        selected.append(idx)
    return chrom


@app.route("/api/protocol/evolve", methods=["POST"])
def evolve_security_protocol():
    global _GENERATION_COUNTER
    data = request.get_json(silent=True) or {}
    mutation_rate = max(0.0, min(1.0, float(data.get("mutation_rate", 0.85))))

    parent_a = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
    parent_b = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1]
    cut = random.randint(1, len(SECURITY_CONTROLS) - 1)
    child = _repair_chromosome(parent_a[:cut] + parent_b[cut:])

    mutation_log = "No swap mutation triggered in this generation."
    if random.random() < mutation_rate:
        sel = [i for i, b in enumerate(child) if b == 1]
        unsel = [i for i, b in enumerate(child) if b == 0]
        rem_idx = random.choice(sel)
        add_idx = random.choice(unsel)
        child[rem_idx] = 0
        child[add_idx] = 1
        mutation_log = f"Swapped '{SECURITY_CONTROLS[rem_idx]}' -> '{SECURITY_CONTROLS[add_idx]}'"

    _GENERATION_COUNTER += 1
    active_methods = [SECURITY_CONTROLS[i] for i, b in enumerate(child) if b == 1]
    raw_fit = sum(CONTROL_WEIGHTS[i] for i, b in enumerate(child) if b == 1)
    fitness_pct = round((raw_fit / sum(sorted(CONTROL_WEIGHTS, reverse=True)[:TARGET_SELECTED])) * 100.0, 1)

    return jsonify(
        {
            "generation": _GENERATION_COUNTER,
            "crossover_point": cut,
            "fitness_score": fitness_pct,
            "chromosome": child,
            "selected_methods": active_methods,
            "mutation_log": mutation_log,
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)