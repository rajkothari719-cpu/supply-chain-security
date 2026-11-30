"""
Idempotent database alignment and synthetic data seeder for supply_chain_security_db.
Ensures all tables required by Tests/pipeline.py, Backend/Models/*, and Data/Processed/*.sql
exist and contain synthetic data.
"""

from __future__ import annotations

import json
import os
import random
import mysql.connector

DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "ninja97")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_NAME = os.environ.get("DB_NAME", "supply_chain_security_db")


def main() -> None:
    conn = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
    )
    cur = conn.cursor()

    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
    cur.execute(f"USE `{DB_NAME}`")

    # 1. Align suppliers table (add generated trust_score column for standalone trustengine.py)
    cur.execute(
        """
        SELECT COUNT(*) FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'suppliers' AND COLUMN_NAME = 'trust_score'
        """,
        (DB_NAME,),
    )
    if cur.fetchone()[0] == 0:
        cur.execute(
            """
            ALTER TABLE suppliers
            ADD COLUMN trust_score DECIMAL(6,2)
            GENERATED ALWAYS AS (
                CASE
                    WHEN direct_trust_score <= 1.0 THEN ROUND(direct_trust_score * 100, 2)
                    ELSE ROUND(direct_trust_score, 2)
                END
            ) VIRTUAL
            """
        )

    # 2. Ensure adversarial_evolution_logs exists (from Data/Processed/person1create.sql)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS adversarial_evolution_logs (
            log_id INT AUTO_INCREMENT PRIMARY KEY,
            generation_number INT NOT NULL,
            best_fitness_score DECIMAL(6,4) NOT NULL,
            average_fitness_score DECIMAL(6,4) NOT NULL,
            best_chromosome VARCHAR(255) NOT NULL,
            simulated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # 3. Ensure SecureShipmentDocuments exists (from Tests/pipeline.py & RSA_SQL)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS SecureShipmentDocuments (
            document_id INT AUTO_INCREMENT PRIMARY KEY,
            shipment_id VARCHAR(64) NOT NULL,
            ciphertext LONGTEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # 4. Seed synthetic trust_propagation_logs if empty
    cur.execute("SELECT COUNT(*) FROM trust_propagation_logs")
    if cur.fetchone()[0] == 0:
        trust_logs = [
            ("S4", "S6", 0.5200, 0.200),
            ("S4", "S7", 0.5460, 0.200),
            ("S4", "S8", 0.4368, 0.200),
            ("S1", "S3", 0.9500, 0.050),
            ("S2", "S5", 0.9016, 0.050),
            ("S3", "S6", 0.8360, 0.050),
            ("S5", "S7", 0.8372, 0.050),
            ("S6", "S8", 0.7392, 0.100),
        ]
        cur.executemany(
            """
            INSERT INTO trust_propagation_logs
                (source_supplier_id, target_supplier_id, propagated_trust_value, decay_factor)
            VALUES (%s, %s, %s, %s)
            """,
            trust_logs,
        )

    # 5. Seed synthetic adversarial_evolution_logs if empty
    cur.execute("SELECT COUNT(*) FROM adversarial_evolution_logs")
    if cur.fetchone()[0] == 0:
        evo_rows = []
        rng = random.Random(42)
        for gen in range(1, 11):
            best_fit = round(0.74 + gen * 0.021 + rng.uniform(0.0, 0.015), 4)
            avg_fit = round(best_fit - rng.uniform(0.06, 0.12), 4)
            bits = [1, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 0]
            rng.shuffle(bits)
            evo_rows.append((gen, min(best_fit, 0.9950), max(avg_fit, 0.5000), "".join(map(str, bits))))
        cur.executemany(
            """
            INSERT INTO adversarial_evolution_logs
                (generation_number, best_fitness_score, average_fitness_score, best_chromosome)
            VALUES (%s, %s, %s, %s)
            """,
            evo_rows,
        )

    # 6. Seed synthetic SecureShipmentDocuments if empty
    cur.execute("SELECT COUNT(*) FROM SecureShipmentDocuments")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT shipment_id FROM shipments LIMIT 10")
        shipment_ids = [r[0] for r in cur.fetchall()] or ["SHP-9042", "SHP-9043", "SHP-9044"]
        docs = []
        for idx, sid in enumerate(shipment_ids, start=1):
            sample_cipher = json.dumps([1104 + idx * 7, 812 + idx * 3, 1945, 429, 1502, 771, 2033, 619])
            docs.append((str(sid), sample_cipher))
        cur.executemany(
            "INSERT INTO SecureShipmentDocuments (shipment_id, ciphertext) VALUES (%s, %s)",
            docs,
        )

    conn.commit()

    # Summary
    cur.execute("SHOW TABLES")
    tables = [r[0] for r in cur.fetchall()]
    print(f"Database '{DB_NAME}' aligned. Table row counts:")
    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM `{t}`")
        print(f"  - {t}: {cur.fetchone()[0]} rows")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
