# QCAI — Quantum Computing & Infrastructure Intelligence Platform
### *Enterprise Real Estate Intelligence, Multi-Modal Cadastral GIS & Dual-Solver Quantum Optimization*

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Qiskit](https://img.shields.io/badge/Qiskit-1.0+-6929C4?style=for-the-badge&logo=qiskit&logoColor=white)](https://qiskit.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React-19.3+-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-7.0+-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Pytest](https://img.shields.io/badge/Tests-599%20Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

---

## 📌 Executive Summary

**QCAI (Quantum Estate X)** is a full-stack, enterprise-grade research and decision platform designed for large-scale real estate infrastructure planning, parcel acquisition, and statutory feasibility analysis. 

The platform bridges real-world cadastral GIS data (**PMRDA Regional Masterplan 2041**, 49 surveyed parcels across 8 Pune industrial/urban corridors) with advanced mathematical optimization. It features a transparent **Dual-Solver Optimization Architecture** that benchmarks variational quantum algorithms (QAOA via Qiskit Aer statevector simulation) against exact classical mixed-integer linear programming (SciPy HiGHS MILP) to ensure absolute scientific rigor without quantum-washing.

---

## 🏛️ Core Architectural Pillars

### 1. Dual-Solver Anti-Quantum Washing Protocol
* **Ground Truth Classical Baseline**: Uses SciPy's HiGHS branch-and-bound MILP solver to compute exact global optima for knapsack parcel allocation problems in milliseconds ($\sim$16.8 ms for native 8-variable problems).
* **QAOA Quantum Formulation**: Formulates multi-objective knapsack problems as Quadratic Unconstrained Binary Optimization (QUBO) and compiles them to Ising Pauli-$Z$ Hamiltonians:
  $$\hat{H}_C = \sum_i h_i \hat{Z}_i + \sum_{i < j} J_{ij} \hat{Z}_i \hat{Z}_j$$
* **High-Performance Simulation**: Features a precomputed $2^N$ diagonal energy evaluation engine vectorized in NumPy ($\langle E \rangle = \mathbf{p}^T \mathbf{E}$) with bounded COBYLA iterations, eliminating simulator bottlenecks.
* **Metric Decoupling & Scientific Honesty**: Decouples Original Business Objectives (Acquisition Cost, Gross Return, Net Profit, $\alpha_{\text{bus}}$) from QUBO Hamiltonian Energy ($E_{\min}$, $E_{\text{QAOA}}$, Penalty Contribution). Never calculates invalid approximation ratios when denominators are zero or objectives differ.
* **Boundary Determinism**: Employs post-selection feasibility candidate filtering across sampled bitstrings. When budgets fall below the cheapest available asset (e.g. ₹8.7 Cr), safely falls back to the guaranteed feasible empty portfolio (₹0.0 Cr cost) rather than presenting false feasibility.

### 2. Multi-Modal Cadastral & Infrastructure GIS
* **49 Surveyed Assets**: Spans 8 strategic corridors in Pune:
  1. *Chakan Industrial Corridor (PUNE-002)* — Automobile & engineering manufacturing hub
  2. *Wagholi East Urban Corridor (PUNE-001)* — Residential & commercial growth zone
  3. *Hinjawadi Phase 3 (PUNE-003)* — Special Economic Zone & IT corridor
  4. *Talegaon Dabhade (PUNE-004)* — Logistics & high-density manufacturing
  5. *Hadapsar Extension (PUNE-005)* — Mixed-use transit expansion
  6. *Pirangut Industrial Corridor (PUNE-006)* — Light industrial & technology park
  7. *Kharadi IT Hub (PUNE-007)* — Class-A commercial IT / BFSI enclave
  8. *Mamurdi PCMC (PUNE-008)* — Expressway logistics and urban fringe
* **8-Layer Spatial Analysis**: Spherical great-circle Haversine distances to Ring Road junctions, Mumbai-Pune Expressway, Metro Line 3 stations, dry ports, and electrical sub-stations.
* **Statutory Floodline Screening**: Cadastral buffers from the Mula-Mutha, Indrayani, and Pavana river corridors (Red/Blue floodlines).

### 3. Statutory 5D Feasibility & UDCPR 2020 Engine
* Evaluates land development suitability under Maharashtra's **Unified Development Control and Promotion Regulations (UDCPR 2020)**.
* **5-Dimensional Scoring Matrix**:
  1. **Financial Feasibility**: Discounted Cash Flow, Net Present Value (NPV), and Internal Rate of Return (IRR).
  2. **Statutory & Regulatory**: FSI utilization, TDR potential, road-width setback constraints, and zoning compliance.
  3. **Infrastructure Proximity**: Access to expressways, power grids, and water logistics.
  4. **Environmental (ESG)**: Carbon footprint, green cover requirements, and hydrology buffers.
  5. **Market Dynamics**: Historical pricing, 6-year and 5-year compound annual growth rates (CAGR).

### 4. Interactive 3D Quantum Lab & Digital Twin
* **3D Volumetric Massing**: Real-time WebGL building envelope visualizer powered by Three.js.
* **3D Bloch Sphere & Circuit Explorer**: Visualizes single-qubit statevectors on the Bloch Sphere and renders full parameterized Qiskit circuits (QASM 2.0 / transpiled basis).
* **Quantum Machine Learning Research**: Variational Quantum Classifiers (VQC Ansatze), Quantum Neural Networks (QNN), and fidelity-based Quantum Kernels.

### 5. Reactive Cross-Module Automation
* **QuantumAutomationBar**: Global one-click control bar allowing users to sync parameters across the entire application.
* **Shared State (`quantumSync`)**: Automatically synchronizes budget constraints, QAOA depth ($p$), shot counts, and corridor selections across Decision Center, Infrastructure Intelligence, and 3D Quantum Lab.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client["Frontend Architecture (React 19 + TypeScript + Vite)"]
        DC["Quantum Asset Decision Center"]
        ICC["Infrastructure Command Center"]
        REIC["Real Estate Intelligence Center"]
        QL["3D Quantum Lab & Studio"]
        QSync["Shared Reactive State (quantumSync.ts)"]
        QBar["QuantumAutomationBar"]
        
        QBar --> QSync
        QSync --> DC
        QSync --> ICC
        QSync --> REIC
        QSync --> QL
    end

    subgraph API["FastAPI Backend Gateway (Port 8000)"]
        RouterWork["/api/workspace/quantum"]
        RouterInfra["/api/infrastructure"]
        RouterIntel["/api/intelligence"]
        RouterCore["/api/quantum-core"]
        RouterLand["/api/parcels"]
    end

    subgraph Engines["Computational Engines"]
        subgraph Quantum["Quantum Optimization Engine"]
            QUBO["QUBO Compiler & Presolver"]
            Ising["Ising Hamiltonian Generator"]
            QAOA["Vectorized QAOA (Qiskit Aer)"]
            Decoder["Endianness-Corrected Decoder"]
        end

        subgraph Classical["Classical Verification Engine"]
            HiGHS["SciPy HiGHS MILP Solver"]
            DP["Dynamic Programming Knapsack"]
            Presolve["Boundary Redundancy Presolver"]
        end

        subgraph Spatial["Spatial & Cadastral Engine"]
            Geo["Haversine Geodetic Index"]
            UDCPR["UDCPR 2020 Statutory Rules"]
            Risk5D["5D Feasibility & ESG Engine"]
        end
    end

    subgraph Data["Persistence & Lineage Layer"]
        DB[("SQLite Master Store (quantum_estate_x.db)")]
        PMRDA["PMRDA Cadastral GIS (49 Assets)"]
    end

    Client <-->|REST / JSON| API
    RouterWork --> Engines
    RouterInfra --> Spatial
    RouterIntel --> Spatial
    RouterCore --> Quantum
    RouterCore --> Classical
    Engines <--> Data
```

---

## 🚀 Quickstart & Local Installation

### Prerequisites
* **Python**: 3.12 or newer
* **Node.js**: 20.x or newer (with npm)
* **Git**: 2.x+

### Option A: One-Click Launchers (Windows)

#### Development Mode (Hot-Reload)
Launches FastAPI on `http://localhost:8000` and Vite dev server on `http://localhost:8080`:
```powershell
.\run_dev.bat
# or in PowerShell:
.\run_dev.ps1
```

#### Production Mode (Unified Single-Port Launch)
Compiles React 19 frontend into optimized static assets and serves both API and SPA directly from FastAPI on `http://localhost:8000`:
```powershell
.\run_production.bat
# or in PowerShell:
.\run_production.ps1
```

---

### Option B: Manual Step-by-Step Setup

#### 1. Clone the Repository
```bash
git clone https://github.com/GloriousKrrish/QCAI_Quantum_Infra_Research_Intelligence.git
cd QCAI_Quantum_Infra_Research_Intelligence
```

#### 2. Backend Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install backend dependencies
pip install --upgrade pip
pip install -r backend/requirements.txt
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run build
cd ..
```

#### 4. Run Server
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
* **Web UI**: [http://localhost:8000](http://localhost:8000)
* **OpenAPI Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)

---

## 🐳 Docker & Containerization

### Run via Docker Compose
Build and run the entire platform with a single command:
```bash
docker compose up --build
```
Access the application at `http://localhost:8000`.

### Build & Run Docker Image Manually
```bash
# Build multi-stage image
docker build -t qcai-platform:latest .

# Run container
docker run -p 8000:8000 --name qcai-app qcai-platform:latest
```

---

## ☁️ Live Cloud Deployment

### 1. Render (1-Click Deployment)
This repository includes a native [`render.yaml`](render.yaml) blueprint:
1. Connect your GitHub repository to [Render](https://dashboard.render.com).
2. Create a new **Blueprint** and select `render.yaml`.
3. Render automatically builds the multi-stage Docker container and exposes the unified service.

### 2. Railway
1. Click **New Project** -> **Deploy from GitHub Repo**.
2. Select `QCAI_Quantum_Infra_Research_Intelligence`.
3. Railway will automatically detect the `Dockerfile` and provision the container.

---

## 🧪 Scientific Verification & Test Suite

The platform includes an automated test suite with **599 passing tests** spanning the quantum compilers, variational circuits, classical solvers, and geospatial engines.

### Run All Pytests
```bash
pytest backend/tests/ -q
```
```text
======================= 599 passed in 72.57s =======================
```

### Reproducible Forensic Audit Benchmarks
The repository contains standalone verification scripts in [`benchmarks/forensics/`](benchmarks/forensics/):

```bash
# 1. 18-Qubit Statevector vs Aer Finite-Shot Equivalence
python benchmarks/forensics/audit_18qubit_equivalence.py

# 2. Fair Classical HiGHS MILP vs QAOA Benchmark
python benchmarks/forensics/audit_fair_benchmark.py

# 3. Budget Range & Extreme Boundary Stress Test (11 Budgets)
python benchmarks/forensics/audit_budget_stress.py

# 4. Boundary Determinism & Feasibility Filter (₹8.7 - ₹9.0 Cr)
python benchmarks/forensics/audit_boundary_determinism.py
```

### Key Benchmark Findings
| Metric | Classical HiGHS MILP | QAOA Simulation (Qiskit Aer) |
|---|---|---|
| **Problem Type** | Native Integer Knapsack | Compiled McCormick QUBO |
| **Variables / Qubits** | 8 Decision Variables | 18 Qubits (8 assets + 10 slacks) |
| **Solving Runtime** | **16.8 ms** | **1.90 s** (p=2, 25 iterations) |
| **Global Optimality** | Guaranteed Exact Optimal | Heuristic Variational Sample |
| **Memory Consumption** | < 12 MB | ~256 MB (Statevector representation) |
| **Hardware Claim** | Classical CPU | Classical CPU Simulation (No physical QPU) |

---

## 📂 Repository Directory Layout

```text
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated GitHub Actions CI workflow
├── backend/
│   ├── app/
│   │   ├── api/                   # 20+ FastAPI route controllers
│   │   ├── core/                  # Configuration & error handlers
│   │   ├── data/
│   │   │   └── storage/           # SQLite master cadastral database
│   │   ├── engines/
│   │   │   ├── data_acquisition/  # Lineage, provenance & orchestrators
│   │   │   ├── geospatial/        # Geodetic projection & UTM 43N
│   │   │   ├── optimization/      # Solver interfaces & decoders
│   │   │   ├── quantum_core/      # QAOA, QUBO, Ising compilers & MILP
│   │   │   ├── quantum_ml/        # VQC, QNN, and Quantum Kernels
│   │   │   └── real_estate/       # 5D feasibility, UDCPR & land intelligence
│   │   └── models/                # Pydantic schemas & database models
│   ├── tests/                     # 599 automated pytest suites
│   ├── main.py                    # Application entrypoint & SPA host
│   └── requirements.txt           # Python dependency manifest
├── frontend/
│   ├── src/
│   │   ├── components/            # UI components (Decision, 3D Lab, GIS)
│   │   ├── hooks/                 # React state hooks & synchronization
│   │   ├── lib/                   # API client & quantumSync state store
│   │   └── pages/                 # Full-page application views
│   ├── package.json               # Node dependency manifest
│   └── vite.config.ts             # Vite configuration
├── benchmarks/
│   └── forensics/                 # Reproducible scientific audit scripts
├── docs/                          # Architecture diagrams & documentation
├── Dockerfile                     # Multi-stage production container
├── docker-compose.yml             # Single-command local deployment
├── render.yaml                    # Render cloud deployment blueprint
├── run_dev.bat / .ps1             # Local development runners
├── run_production.bat / .ps1      # Local production runners
├── LICENSE                        # MIT Open-Source License
└── README.md                      # Platform documentation
```

---

## 📜 Scientific Publications & Audit Documentation

For comprehensive research methodology and mathematical proofs, refer to the included audit documentation:
* [`QUANTUM_ESTATE_X_FINAL_QUANTUM_AND_MARKET_AUDIT.md`](QUANTUM_ESTATE_X_FINAL_QUANTUM_AND_MARKET_AUDIT.md) — Comprehensive technical audit of market CAGR and quantum mechanics.
* [`QUANTUM_ESTATE_X_POST_FIX_FORENSIC_REPORT.md`](QUANTUM_ESTATE_X_POST_FIX_FORENSIC_REPORT.md) — Mathematical equivalence proofs and benchmark validations.
* [`QUANTUM_ESTATE_X_SCIENTIFIC_RELEASE_READINESS.md`](QUANTUM_ESTATE_X_SCIENTIFIC_RELEASE_READINESS.md) — Decoupled metrics and anti-quantum washing guidelines.
* [`QUANTUM_ESTATE_X_FINAL_RELEASE_NOTES.md`](QUANTUM_ESTATE_X_FINAL_RELEASE_NOTES.md) — Verification summaries and release classification.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author & Acknowledgments

* **Lead Architect & Developer**: [Krrish Pawar](https://github.com/GloriousKrrish)
* **Ecosystem**: Quantum Estate X / QCAI Platform
* **Technologies**: Qiskit, SciPy, FastAPI, React 19, Three.js, MapLibre GL
