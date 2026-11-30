from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd

try:
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False

COLD_STORAGE_MAX_TEMP = 10.0
DRY_STORAGE_MAX_HUMIDITY = 60.0


@dataclass
class DecisionNode:
    """Explicit binary tree node for Unit 6 Decision Tree classification."""
    question: str
    feature: Optional[str] = None
    operator: Optional[str] = None
    threshold: Any = None
    yes_branch: Optional["DecisionNode"] = None
    no_branch: Optional["DecisionNode"] = None
    label: Optional[str] = None

    def is_leaf(self) -> bool:
        return self.label is not None


def build_cargo_decision_tree() -> DecisionNode:
    """
    Builds the cargo routing decision tree matching the specification:
    Perishable? -> Yes -> Cold Storage
                -> No  -> Fragile? -> Yes -> Cushioned / Shock-Safe Handling
                                   -> No  -> Humidity > 60%? -> Yes -> Dry Storage
                                                             -> No  -> Standard Warehouse
    """
    dry_or_standard = DecisionNode(
        question=f"Humidity > {DRY_STORAGE_MAX_HUMIDITY}%?",
        feature="humidity",
        operator=">",
        threshold=DRY_STORAGE_MAX_HUMIDITY,
        yes_branch=DecisionNode(question="", label="Dry Storage (Dehumidified)"),
        no_branch=DecisionNode(question="", label="Standard Warehouse"),
    )

    fragile_node = DecisionNode(
        question="Fragile?",
        feature="is_fragile",
        operator="==",
        threshold=True,
        yes_branch=DecisionNode(question="", label="Fragile / Shock-Safe Storage"),
        no_branch=dry_or_standard,
    )

    root = DecisionNode(
        question="Perishable (or Temp < 10°C)?",
        feature="is_perishable",
        operator="==",
        threshold=True,
        yes_branch=DecisionNode(question="", label="Cold Storage"),
        no_branch=fragile_node,
    )
    return root


def print_tree(node: DecisionNode, indent: str = "") -> None:
    if node.is_leaf():
        print(f"{indent}--> [{node.label}]")
        return
    print(f"{indent}{node.question}")
    if node.yes_branch:
        print(f"{indent} ├── Yes:")
        print_tree(node.yes_branch, indent + " │    ")
    if node.no_branch:
        print(f"{indent} └── No:")
        print_tree(node.no_branch, indent + "      ")


def classify_row(row: pd.Series, root: DecisionNode) -> str:
    if pd.isna(row.get("temperature")) or pd.isna(row.get("humidity")):
        return "Manual Review (missing sensor data)"

    # Infer perishable automatically if sensor temp < 10°C when flag is not explicitly True
    effective_row = row.to_dict()
    if effective_row.get("temperature", 25.0) < COLD_STORAGE_MAX_TEMP:
        effective_row["is_perishable"] = True

    node = root
    while not node.is_leaf():
        val = effective_row.get(node.feature)
        if node.operator == "==":
            cond = bool(val == node.threshold)
        elif node.operator == ">":
            cond = bool(val > node.threshold)
        elif node.operator == "<":
            cond = bool(val < node.threshold)
        else:
            cond = False

        node = node.yes_branch if cond else node.no_branch  # type: ignore[assignment]

    return node.label or "Standard Warehouse"


def fetch_cargo_data() -> pd.DataFrame:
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
                df = pd.read_sql(
                    text("SELECT temperature, humidity FROM shipment_telemetry"),
                    con=conn,
                )
            engine.dispose()
            if not df.empty:
                df["is_perishable"] = df["temperature"] < COLD_STORAGE_MAX_TEMP
                df["is_fragile"] = False
                return df
            print("[warn] Query returned no rows; falling back to synthetic data.")
        except Exception as exc:
            print(f"[warn] DB fetch failed ({exc}); falling back to synthetic data.")

    print("[info] Using synthetic demo cargo & telemetry dataset.")
    rng = np.random.default_rng(42)
    n = 300
    temps = rng.uniform(-5, 35, n).round(1)
    hums = rng.uniform(20, 90, n).round(1)
    perishable = (temps < COLD_STORAGE_MAX_TEMP) | (rng.random(n) < 0.15)
    fragile = (~perishable) & (rng.random(n) < 0.25)

    return pd.DataFrame(
        {
            "temperature": temps,
            "humidity": hums,
            "is_perishable": perishable,
            "is_fragile": fragile,
        }
    )


def run_decision_tree() -> Dict[str, Any]:
    tree = build_cargo_decision_tree()
    print("\n---CARGO DECISION TREE ---")
    print_tree(tree)

    df = fetch_cargo_data()
    df["storage_classification"] = df.apply(lambda r: classify_row(r, tree), axis=1)

    counts = df["storage_classification"].value_counts()
    print(f"\nClassified {len(df)} shipments:")
    for label, count in counts.items():
        print(f" {label:<38} {count:>5}  ({count / len(df) * 100:.1f}%)")

    return {"tree": tree, "classified_df": df, "distribution": counts.to_dict()}


if __name__ == "__main__":
    run_decision_tree()