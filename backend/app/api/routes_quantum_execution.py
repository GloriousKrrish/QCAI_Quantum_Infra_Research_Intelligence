"""
FastAPI Router for Quantum Execution Studio.

Exposes REST contracts for:
- POST /api/quantum-execution/run
- GET  /api/quantum-execution/industry-presets
- GET  /api/quantum-execution/experiments
- GET  /api/quantum-execution/experiments/{execution_id}
- GET  /api/quantum-execution/reports/{execution_id}/markdown
- POST /api/quantum-execution/deconstruct-circuit
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.app.engines.quantum_core.schemas_execution import (
    IndustryProblemPresetSchema,
    QuantumStudioExecutionRequest,
    QuantumStudioExecutionResponse,
    DeconstructedCircuitSchema,
)
from backend.app.engines.quantum_core.execution_studio_engine import (
    QuantumExecutionStudioEngine,
)
from backend.app.engines.quantum_core.experiment_registry import (
    QuantumExperimentRegistry,
    QuantumExperimentRecord,
)
from backend.app.engines.quantum.circuit_engine import build_qiskit_circuit

router = APIRouter(prefix="/api/quantum-execution", tags=["Quantum Execution Studio"])


@router.get("/health")
async def get_execution_studio_health() -> Dict[str, Any]:
    """Health check for Quantum Execution Studio engine."""
    import qiskit
    import qiskit_aer

    return {
        "status": "OPERATIONAL",
        "service": "Quantum Execution Studio",
        "qiskit_version": qiskit.__version__,
        "qiskit_aer_version": qiskit_aer.__version__,
        "backend": "Qiskit AerSimulator (CPU C++)",
        "capabilities": [
            "Circuit Deconstruction & Transpilation",
            "Real Statevector & Density Matrix Analysis",
            "Bloch Sphere Single-Qubit Reduced States",
            "Live Classical-Quantum Optimization Monitor",
            "Measurement Distribution & Raw Counts Export",
            "QUBO & Ising Hamiltonian Pauli Inspection",
            "Hardware Realism Noise Laboratory",
            "Industry Problem Presets (Land, Infra, Logistics, Energy)",
            "Immutable Reproducibility Ledger",
        ],
    }


@router.get("/industry-presets", response_model=List[IndustryProblemPresetSchema])
async def list_industry_problem_presets() -> List[IndustryProblemPresetSchema]:
    """Lists pre-compiled real-world industry problem presets for QAOA/VQE execution."""
    return QuantumExecutionStudioEngine.get_industry_presets()


@router.post("/run", response_model=QuantumStudioExecutionResponse)
async def run_quantum_studio_execution(
    req: QuantumStudioExecutionRequest,
) -> QuantumStudioExecutionResponse:
    """
    Executes end-to-end Quantum Studio workflow on Qiskit Aer:
    Formulates problem -> Synthesizes circuit -> Transpiles -> Optimizes parameters ->
    Samples measurements -> Extracts statevector & density matrices -> Runs noise comparison ->
    Persists experiment record.
    """
    try:
        response = QuantumExecutionStudioEngine.execute_studio_workflow(req)
        return response
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Quantum execution studio error: {str(exc)}",
        )


class CustomCircuitDeconstructRequest(BaseModel):
    num_qubits: int = Field(ge=1, le=12)
    operations: List[Dict[str, Any]]
    transpile_basis: Optional[List[str]] = Field(default=["u", "cx"])


@router.post("/deconstruct-circuit", response_model=DeconstructedCircuitSchema)
async def deconstruct_custom_circuit(
    req: CustomCircuitDeconstructRequest,
) -> DeconstructedCircuitSchema:
    """
    Deconstructs a user-defined gate sequence into structured wires, gate instructions,
    depth, ops breakdown, ASCII diagram, and transpiled form.
    """
    try:
        qc = build_qiskit_circuit(
            num_qubits=req.num_qubits,
            operations=req.operations,
            with_measurements=True,
        )
        return QuantumExecutionStudioEngine.deconstruct_circuit(
            qc=qc,
            transpile_basis=req.transpile_basis,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Circuit deconstruction failed: {str(exc)}",
        )


def _sync_experiments_from_disk() -> None:
    """Synchronizes persisted experiment records from disk into the registry."""
    import os
    import json
    dir_path = os.path.join(os.path.dirname(__file__), "..", "data", "studio_experiments")
    if os.path.exists(dir_path):
        for fname in os.listdir(dir_path):
            if fname.endswith(".json"):
                eid = fname[:-5]
                if eid not in QuantumExperimentRegistry._EXPERIMENTS:
                    try:
                        with open(os.path.join(dir_path, fname), "r", encoding="utf-8") as f:
                            data = json.load(f)
                        mon = data.get("execution_monitor", {})
                        rec = QuantumExperimentRecord(
                            experiment_id=eid,
                            problem_name=data.get("problem_name", "Quantum Problem"),
                            experiment_type="QAOA_EXECUTION_STUDIO",
                            reproducibility_hash=data.get("reproducibility_hash", ""),
                            solvers_evaluated=[mon.get("algorithm", "QAOA")],
                            best_solver="QAOA",
                            best_objective=float(mon.get("final_objective", 0.0)),
                            is_feasible=True,
                            runtime_total_ms=float(mon.get("total_runtime_ms", 0.0)),
                            parameters={
                                "num_qubits": mon.get("num_qubits", 6),
                                "shots": mon.get("shots", 1024),
                                "circuit_depth": mon.get("circuit_depth", 10),
                            },
                            results={
                                "best_bitstring": mon.get("best_bitstring", ""),
                                "measurement_distribution": data.get("measurement_distribution", {}),
                            },
                            created_at=data.get("timestamp", ""),
                            timestamp=float(os.path.getmtime(os.path.join(dir_path, fname))),
                        )
                        QuantumExperimentRegistry._EXPERIMENTS[eid] = rec
                    except Exception:
                        pass


@router.get("/experiments")
async def list_studio_experiments() -> List[Dict[str, Any]]:
    """Lists all executed experiments in the session and persistent store."""
    _sync_experiments_from_disk()
    records = list(QuantumExperimentRegistry._EXPERIMENTS.values())
    return [
        {
            "experiment_id": r.experiment_id,
            "problem_name": r.problem_name,
            "experiment_type": r.experiment_type,
            "reproducibility_hash": r.reproducibility_hash,
            "best_solver": r.best_solver,
            "best_objective": r.best_objective,
            "is_feasible": r.is_feasible,
            "runtime_total_ms": r.runtime_total_ms,
            "created_at": r.created_at,
            "parameters": r.parameters,
        }
        for r in sorted(records, key=lambda x: x.timestamp, reverse=True)
    ]


@router.get("/experiments/{execution_id}")
async def get_studio_experiment(execution_id: str) -> Dict[str, Any]:
    """Retrieves full experiment record by execution ID."""
    _sync_experiments_from_disk()
    record = QuantumExperimentRegistry._EXPERIMENTS.get(execution_id)
    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Experiment '{execution_id}' not found in registry.",
        )
    return {
        "experiment_id": record.experiment_id,
        "problem_name": record.problem_name,
        "experiment_type": record.experiment_type,
        "reproducibility_hash": record.reproducibility_hash,
        "solvers_evaluated": record.solvers_evaluated,
        "best_solver": record.best_solver,
        "best_objective": record.best_objective,
        "is_feasible": record.is_feasible,
        "runtime_total_ms": record.runtime_total_ms,
        "parameters": record.parameters,
        "results": record.results,
        "created_at": record.created_at,
        "timestamp": record.timestamp,
    }


@router.get("/experiments/{execution_id}/restore", response_model=QuantumStudioExecutionResponse)
async def restore_studio_experiment(execution_id: str) -> QuantumStudioExecutionResponse:
    """Restores complete quantum studio execution response for reloading into the UI."""
    resp = QuantumExecutionStudioEngine.restore_studio_experiment(execution_id)
    if not resp:
        raise HTTPException(
            status_code=404,
            detail=f"Experiment '{execution_id}' could not be restored.",
        )
    return resp


@router.get("/reports/{execution_id}/markdown")
async def get_studio_experiment_markdown_report(execution_id: str) -> Dict[str, str]:
    """Generates comprehensive scientific Markdown reproducibility report for experiment."""
    record = QuantumExperimentRegistry._EXPERIMENTS.get(execution_id)
    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Experiment '{execution_id}' not found in registry.",
        )

    p = record.parameters
    r = record.results
    md_content = f"""# QUANTUM ESTATE X — SCIENTIFIC REPRODUCIBILITY REPORT
## Experiment ID: `{record.experiment_id}`
**Problem:** {record.problem_name}  
**Execution Timestamp:** `{record.created_at}`  
**Cryptographic SHA-256 Fingerprint:** `{record.reproducibility_hash}`  

---

### 1. Execution Configuration
- **Algorithm:** `{p.get('problem_type', 'QAOA')}` (Depth p={p.get('depth_p', 'N/A')})
- **Classical Optimizer:** `{p.get('optimizer', 'COBYLA')}`
- **Simulation Shots:** `{p.get('shots', 'N/A')}`
- **Random Seed:** `{p.get('seed', 'N/A')}`
- **Qubit Count:** `{p.get('num_qubits', 'N/A')}`
- **Simulation Engine:** Qiskit AerSimulator (CPU C++)

---

### 2. Computational Results
- **Best Measured Solution:** `{r.get('best_bitstring', 'N/A')}`
- **Best Objective / Energy:** `{record.best_objective:.4f}`
- **Feasibility Rate:** `{r.get('feasibility_pct', 0.0):.2f}%`
- **Total Runtime:** `{record.runtime_total_ms:.2f} ms`
- **Optimizer Iterations:** `{r.get('iterations', 0)}`
- **Circuit Depth:** `{r.get('circuit_depth', 'N/A')}`

---

### 3. Scientific Verification & Reproducibility Notice
All quantum circuits were generated parametrically from the exact domain Hamiltonian.
Simulation executed locally on Qiskit Aer with endianness-corrected bitstring parsing.
No external cloud APIs or closed subscriptions required.
"""
    return {
        "execution_id": execution_id,
        "markdown_report": md_content,
    }


# ─────────────────────────────────────────────────────────────────────────────
# EXPORT ENDPOINTS: QUANTUM EXECUTION STUDIO
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/industry-presets/export/csv", summary="Export Industry Presets to CSV")
async def export_industry_presets_csv():
    from backend.app.services.export_service import create_csv_response
    presets = QuantumExecutionStudioEngine.get_industry_presets()
    rows = []
    for p in presets:
        rows.append({
            "preset_id": p.preset_id,
            "title": p.title,
            "domain": p.domain,
            "num_variables": p.num_variables,
            "description": p.description,
        })
    return create_csv_response(rows=rows, filename="quantum_execution_industry_presets.csv")


@router.get("/industry-presets/export/json", summary="Export Industry Presets to JSON")
async def export_industry_presets_json():
    from backend.app.services.export_service import create_json_response
    presets = QuantumExecutionStudioEngine.get_industry_presets()
    return create_json_response(data=[p.model_dump() for p in presets], filename="quantum_execution_industry_presets.json")


def _rec_field(record: Any, key: str, default: Any = None) -> Any:
    return record.get(key, default) if isinstance(record, dict) else getattr(record, key, default)


@router.get("/experiments/{execution_id}/export/csv", summary="Export Experiment Counts to CSV")
async def export_experiment_counts_csv(execution_id: str):
    from backend.app.services.export_service import create_csv_response
    record = QuantumExperimentRegistry.get_experiment(execution_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Experiment '{execution_id}' not found.")
    r = _rec_field(record, "results", {}) or {}
    counts = r.get("counts", {}) if isinstance(r, dict) else {}
    rows = [{"bitstring": k, "frequency": v} for k, v in counts.items()]
    return create_csv_response(rows=rows or [{"bitstring": "N/A", "frequency": 0}], filename=f"experiment_{execution_id}_counts.csv")


@router.get("/experiments/{execution_id}/export/report", summary="Export Experiment to Printable HTML Report")
async def export_experiment_report(execution_id: str):
    from backend.app.services.export_service import create_html_report_response
    record = QuantumExperimentRegistry.get_experiment(execution_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Experiment '{execution_id}' not found.")

    p = _rec_field(record, "parameters", {}) or {}
    r = _rec_field(record, "results", {}) or {}
    exp_id = _rec_field(record, "experiment_id", execution_id)
    prob_name = _rec_field(record, "problem_name", "Quantum Execution")
    best_obj = float(_rec_field(record, "best_objective", 0.0) or 0.0)
    runtime_ms = float(_rec_field(record, "runtime_total_ms", 0.0) or 0.0)
    created_at = _rec_field(record, "created_at", "")
    rep_hash = str(_rec_field(record, "reproducibility_hash", "") or "")

    table_rows = [
        ["Problem Name", prob_name],
        ["Best Bitstring", r.get("best_bitstring", "N/A")],
        ["Best Energy / Objective", f"{best_obj:.4f}"],
        ["Feasibility Rate", f"{float(r.get('feasibility_pct', 0.0) or 0.0):.2f}%"],
        ["Total Runtime", f"{runtime_ms:.2f} ms"],
        ["Circuit Depth", str(r.get("circuit_depth", "N/A"))],
        ["Simulation Shots", str(p.get("shots", "N/A"))],
    ]

    tables = [{
        "title": "Quantum Execution Output & Solver Metrics",
        "headers": ["Metric", "Value"],
        "rows": table_rows,
    }]

    metadata = {
        "execution_id": exp_id,
        "algorithm": p.get("problem_type", "QAOA"),
        "optimizer": p.get("optimizer", "COBYLA"),
        "created_at": created_at,
        "sha256_hash": rep_hash[:16] + "...",
    }

    return create_html_report_response(
        title="Quantum Execution Studio Scientific Dossier",
        subtitle=f"Run Artifact {exp_id} — {prob_name}",
        metadata=metadata,
        tables=tables,
        notes="Simulation executed on local Qiskit Aer simulator with endianness-corrected bitstring parsing.",
        filename=f"execution_{execution_id}_report.html",
    )


@router.get("/experiments/{execution_id}/export/pdf", summary="Export Experiment to Genuine Binary PDF")
async def export_experiment_pdf(execution_id: str):
    from backend.app.services.export_service import create_pdf_response
    record = QuantumExperimentRegistry.get_experiment(execution_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Experiment '{execution_id}' not found.")

    p = _rec_field(record, "parameters", {}) or {}
    r = _rec_field(record, "results", {}) or {}
    exp_id = _rec_field(record, "experiment_id", execution_id)
    prob_name = _rec_field(record, "problem_name", "Quantum Execution")
    best_obj = float(_rec_field(record, "best_objective", 0.0) or 0.0)
    runtime_ms = float(_rec_field(record, "runtime_total_ms", 0.0) or 0.0)
    created_at = _rec_field(record, "created_at", "")
    rep_hash = str(_rec_field(record, "reproducibility_hash", "") or "")

    table_rows = [
        ["Problem Name", prob_name],
        ["Best Bitstring", r.get("best_bitstring", "N/A")],
        ["Best Energy / Objective", f"{best_obj:.4f}"],
        ["Feasibility Rate", f"{float(r.get('feasibility_pct', 0.0) or 0.0):.2f}%"],
        ["Total Runtime", f"{runtime_ms:.2f} ms"],
        ["Circuit Depth", str(r.get("circuit_depth", "N/A"))],
        ["Simulation Shots", str(p.get("shots", "N/A"))],
    ]

    tables = [{
        "title": "Quantum Execution Output & Solver Metrics",
        "headers": ["Metric", "Value"],
        "rows": table_rows,
    }]

    metadata = {
        "execution_id": exp_id,
        "algorithm": p.get("problem_type", "QAOA"),
        "optimizer": p.get("optimizer", "COBYLA"),
        "created_at": created_at,
        "sha256_hash": rep_hash[:16] + "...",
    }

    return create_pdf_response(
        title="Quantum Execution Studio Scientific Dossier",
        subtitle=f"Run Artifact {exp_id} — {prob_name}",
        metadata=metadata,
        tables=tables,
        notes="Simulation executed on local Qiskit Aer simulator with endianness-corrected bitstring parsing.",
        filename=f"execution_{execution_id}_report.pdf",
    )
