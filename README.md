# Aegis Supply — Supply Chain Security & Adaptive Logistics Platform

A full-stack supply chain security, provenance verification, and adaptive logistics intelligence platform built with **Flask**, **MySQL**, and **React (Vite + Tailwind CSS)**.

---

## Architecture & Core Modules

The platform integrates **9 verification and optimization modules** into a unified Flask API (`Tests/pipeline.py`) and interactive React dashboard (`Frontend/src/App.jsx`):

| # | Module | Backend Model | API Endpoint(s) |
|---|--------|---------------|-----------------|
| 1 | **Regulatory Compliance** (Propositional Logic) | `Backend/Models/Compliance/Compliance.py` | `/api/compliance/audit` |
| 2 | **Supply Provenance** (Posets & Hasse Diagrams) | `Backend/Models/Relations/relations.py` | `/api/relations/hasse-live`, `/api/relations/hasse` |
| 3 | **Batch Integrity** (Combinatorics & Checksums) | `Backend/Models/Counting/Counting.py` | `/api/freight/combinatorics` |
| 4 | **Cryptographic Manifest Vault** (RSA) | `Backend/Models/RSA/RSA.py`, `Backend/Models/RSA/RSA_SQL` | `/api/crypto/rsa-vault` |
| 5 | **Corridor Capacity & Bottlenecks** (Max Flow / Min Cut) | `Backend/Models/Graph/graph.py` | `/api/routing/live-max-flow` |
| 6 | **Counterparty Risk & Trust Propagation** | `Backend/Models/Trust/trustengine.py` | `/api/trust/propagate` |
| 7 | **Telemetry Stream Optimizer** (Huffman Coding) | `Backend/Models/Huffman/huffman.py` | `/api/telemetry/compress` |
| 8 | **Smart Storage & Handling** (Decision Tree) | `Backend/Models/Decision_Tree/decisiontree.py` | `/api/cargo/classify` |
| 9 | **Adaptive Protocol Optimizer** (Genetic Evolution) | `Backend/Models/Evolution/evolution.py` | `/api/protocol/evolve` |

---

## Project Structure

```text
supply-chain-security/
├── Backend/
│   ├── Database/
│   │   └── init_synthetic_db.py    # Idempotent MySQL schema alignment & synthetic seeder
│   └── Models/
│       ├── Compliance/
│       ├── Counting/
│       ├── Decision_Tree/
│       ├── Evolution/
│       ├── Graph/
│       ├── Huffman/
│       ├── RSA/
│       ├── Relations/
│       └── Trust/
├── Data/
│   ├── Processed/
│   │   ├── database_schema.sql     # Core MySQL schema
│   │   ├── person1create.sql       # Evolution logs table schema
│   │   ├── seed.sql                # Initial suppliers & routes seed
│   │   └── load_dataset.py         # CSV-to-MySQL ETL script
│   └── Raw/                        # Source logistics & trust CSV datasets
├── Frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       └── main.jsx
└── Tests/
    └── pipeline.py                 # Unified Flask API server (port 5000)
```

---

## Getting Started

### Prerequisites
- **Python 3.10+** (or `uv`)
- **Node.js 18+** & **npm**
- **MySQL Server 8.0**

### 1. Python Environment & Dependencies
```powershell
uv venv .venv
uv pip install --python .venv\Scripts\python.exe flask flask-cors mysql-connector-python networkx numpy pandas scikit-learn sqlalchemy
```

### 2. Database Setup (`supply_chain_security_db`)
Configure MySQL credentials via environment variables (`DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`) if different from defaults (`root`, `localhost:3306`, `supply_chain_security_db`), then initialize and seed the synthetic tables:
```powershell
.venv\Scripts\python.exe Backend\Database\init_synthetic_db.py
```

### 3. Run the Backend (Flask API)
```powershell
.venv\Scripts\python.exe Tests\pipeline.py
```
The API server starts on `http://127.0.0.1:5000` (health check: `GET /api/status`).

### 4. Run the Frontend (Vite + React)
```powershell
cd Frontend
npm install
npm run dev
```
The dashboard is served at `http://localhost:5173/`.
