"""
FastAPI Router for Quantum Research Laboratory (QX-03).

Exposes REST contracts for:
- GET  /api/quantum-research/health
- GET  /api/quantum-research/gates/catalog
- POST /api/quantum-research/gates/apply
- POST /api/quantum-research/circuits/compose
- POST /api/quantum-research/circuits/execute
- POST /api/quantum-research/circuits/step-by-step
- POST /api/quantum-research/states/prepare
- POST /api/quantum-research/experiments/superposition
- POST /api/quantum-research/experiments/entanglement
- POST /api/quantum-research/experiments/measurement
- POST /api/quantum-research/algorithms/{algorithm}/execute
- GET  /api/quantum-research/notebook/experiments
- POST /api/quantum-research/notebook/experiments
- GET  /api/quantum-research/notebook/experiments/{id}
- GET  /api/quantum-research/notebook/reports/{id}/markdown
- POST /api/quantum-research/bridge/send-to-studio
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

import qiskit
import qiskit_aer

from backend.app.engines.quantum_core.research_lab_engine import (
    RESEARCH_GATE_CATALOG,
    QuantumResearchLabEngine,
)

router = APIRouter(prefix="/api/quantum-research", tags=["Quantum Research Laboratory"])


# ─────────────────────────────────────────────────────────────────────────────
# REQUEST & RESPONSE SCHEMAS
# ─────────────────────────────────────────────────────────────────────────────
class GateApplyRequest(BaseModel):
    gate_id: str
    initial_basis: str = "|0⟩"
    param: Optional[float] = None


class CircuitComposeRequest(BaseModel):
    num_qubits: int = Field(default=3, ge=1, le=12)
    num_clbits: int = Field(default=0, ge=0, le=12)
    operations: List[Dict[str, Any]] = Field(default_factory=list)


class CircuitExecuteRequest(BaseModel):
    num_qubits: int = Field(default=3, ge=1, le=12)
    num_clbits: int = Field(default=0, ge=0, le=12)
    operations: List[Dict[str, Any]] = Field(default_factory=list)
    shots: int = Field(default=2048, ge=100, le=10000)
    seed: Optional[int] = 42


class QasmImportRequest(BaseModel):
    qasm_text: str = Field(..., description="OpenQASM 2.0 or 3.0 source text")
    format_version: Optional[str] = Field(default="auto", description="'2.0', '3.0', or 'auto'")


class QasmImportResponse(BaseModel):
    success: bool = True
    format_version: str
    num_qubits: int
    num_clbits: int
    operations: List[Dict[str, Any]]
    circuit: Dict[str, Any]
    warnings: List[str] = Field(default_factory=list)


class StatePrepareRequest(BaseModel):
    prep_type: str = Field(default="computational_basis")
    params: Dict[str, Any] = Field(default_factory=dict)


class SuperpositionStudyRequest(BaseModel):
    qubit_count: int = Field(default=3, ge=1, le=8)
    shots: int = Field(default=4096, ge=100, le=10000)


class EntanglementStudyRequest(BaseModel):
    system_type: str = Field(default="bell_phi_plus")


class MeasurementStudyRequest(BaseModel):
    state_type: str = Field(default="plus_state")
    basis: str = Field(default="Z")
    shots: int = Field(default=2048, ge=100, le=10000)


class AlgorithmExecuteRequest(BaseModel):
    params: Dict[str, Any] = Field(default_factory=dict)


class NotebookSaveRequest(BaseModel):
    title: str
    hypothesis: str
    experiment_type: str
    circuit_ops: List[Dict[str, Any]]
    num_qubits: int
    results_data: Dict[str, Any]
    observations: str = ""


class SendToStudioRequest(BaseModel):
    num_qubits: int = Field(default=3, ge=1, le=12)
    num_clbits: int = Field(default=0, ge=0, le=12)
    operations: List[Dict[str, Any]] = Field(default_factory=list)
    qaoa_depth_p: int = Field(default=2, ge=1, le=4)
    preset_id: Optional[str] = "custom_circuit"


# ─────────────────────────────────────────────────────────────────────────────
# 1. HEALTH & METADATA
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/health")
async def get_research_lab_health() -> Dict[str, Any]:
    """Health check and capability verification for Quantum Research Laboratory."""
    return {
        "status": "OPERATIONAL",
        "service": "Quantum Research Laboratory (QX-03)",
        "qiskit_version": qiskit.__version__,
        "qiskit_aer_version": qiskit_aer.__version__,
        "backend": "Qiskit AerSimulator (C++ CPU emulated local simulation)",
        "modules": [
            "1. Circuit Composer (OpenQASM 2.0 & 3.0, ASCII, Step-by-Step State Evolution)",
            "2. Quantum Gate Laboratory (18+ Single & Multi-Qubit Unitary Matrices)",
            "3. State Preparation Lab (Basis, Bloch Spheres, Bell, GHZ, W-State, Custom Amplitudes)",
            "4. Superposition Explorer (Hadamard Coherence & Wavepacket Collapse)",
            "5. Entanglement Laboratory (Partial Traces, Concurrence, Von Neumann Entropy)",
            "6. Measurement Laboratory (Z, X, Y Measurement Rotations & Statistical Histograms)",
            "7. Quantum Algorithm Playground (Deutsch-Jozsa, BV, Grover, Teleportation, Superdense, QFT, QPE, VQE)",
            "8. Research Experiment Notebook (Immutable SHA-256 Provenance & Markdown Reports)",
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. QUANTUM GATE LABORATORY
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/gates/catalog")
async def get_gate_catalog() -> List[Dict[str, Any]]:
    """Returns the full catalog of single-qubit and multi-qubit quantum gates."""
    return list(RESEARCH_GATE_CATALOG.values())


@router.post("/gates/apply")
async def apply_gate_experiment(req: GateApplyRequest) -> Dict[str, Any]:
    """Applies a gate to an initial single-qubit state and returns before & after states."""
    try:
        return QuantumResearchLabEngine.apply_single_gate_experiment(
            gate_id=req.gate_id,
            initial_basis=req.initial_basis,
            param=req.param,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 3. CIRCUIT COMPOSER & STEP-BY-STEP SIMULATION
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/circuits/import-qasm", response_model=QasmImportResponse)
async def import_qasm_circuit(req: QasmImportRequest) -> QasmImportResponse:
    """Parses and validates OpenQASM 2.0 or 3.0 source text and reconstructs circuit composer operations."""
    try:
        detected_version, num_qubits, num_clbits, operations, deconstructed = (
            QuantumResearchLabEngine.parse_and_reconstruct_qasm(
                qasm_text=req.qasm_text,
                format_version=req.format_version or "auto",
            )
        )
        return QasmImportResponse(
            success=True,
            format_version=detected_version,
            num_qubits=num_qubits,
            num_clbits=num_clbits,
            operations=operations,
            circuit=deconstructed,
        )
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"OpenQASM import error: {str(e)}")


@router.post("/circuits/compose")
async def compose_circuit(req: CircuitComposeRequest) -> Dict[str, Any]:
    """Validates and deconstructs an interactive circuit (wires, gates, depth, QASM 2/3, ASCII)."""
    try:
        qc = QuantumResearchLabEngine.build_circuit_from_ops(
            num_qubits=req.num_qubits,
            num_clbits=req.num_clbits,
            operations=req.operations,
        )
        return QuantumResearchLabEngine.deconstruct_circuit(qc)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/circuits/execute")
async def execute_circuit(req: CircuitExecuteRequest) -> Dict[str, Any]:
    """Executes circuit on Qiskit Aer: exact statevector + shot counts."""
    try:
        qc = QuantumResearchLabEngine.build_circuit_from_ops(
            num_qubits=req.num_qubits,
            num_clbits=req.num_clbits,
            operations=req.operations,
        )
        deconstructed = QuantumResearchLabEngine.deconstruct_circuit(qc)

        # Unitary state analysis (without measurements)
        unitary_ops = [op for op in req.operations if op.get("gate", "").upper() not in ["MEASURE", "BARRIER"]]
        qc_unitary = QuantumResearchLabEngine.build_circuit_from_ops(req.num_qubits, 0, unitary_ops)
        state_analysis = QuantumResearchLabEngine.compute_state_analysis(qc_unitary)

        # Measurement sampling
        meas_res = QuantumResearchLabEngine.execute_circuit_with_shots(
            qc=qc,
            shots=req.shots,
            seed=req.seed,
        )

        return {
            "circuit": deconstructed,
            "state_analysis": state_analysis,
            "measurements": meas_res,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/circuits/step-by-step")
async def get_step_by_step_evolution(req: CircuitComposeRequest) -> List[Dict[str, Any]]:
    """Calculates cumulative statevector evolution after each individual gate step."""
    try:
        return QuantumResearchLabEngine.simulate_step_by_step(
            num_qubits=req.num_qubits,
            operations=req.operations,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 4. STATE PREPARATION LAB
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/states/prepare")
async def prepare_quantum_state(req: StatePrepareRequest) -> Dict[str, Any]:
    """Prepares arbitrary normalized, basis, Bloch, Bell, GHZ, or W states."""
    try:
        return QuantumResearchLabEngine.prepare_quantum_state(
            prep_type=req.prep_type,
            params=req.params,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 5. SUPERPOSITION & STATE COLLAPSE EXPLORER
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/experiments/superposition")
async def run_superposition_experiment(req: SuperpositionStudyRequest) -> Dict[str, Any]:
    """Executes Hadamard superposition study and compares theoretical vs sampled outcomes."""
    try:
        return QuantumResearchLabEngine.run_superposition_study(
            qubit_count=req.qubit_count,
            shots=req.shots,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 6. ENTANGLEMENT LABORATORY
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/experiments/entanglement")
async def run_entanglement_experiment(req: EntanglementStudyRequest) -> Dict[str, Any]:
    """Analyzes quantum entanglement, reduced density matrices, partial trace, and entropy."""
    try:
        return QuantumResearchLabEngine.run_entanglement_study(
            system_type=req.system_type,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 7. MEASUREMENT LABORATORY
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/experiments/measurement")
async def run_measurement_experiment(req: MeasurementStudyRequest) -> Dict[str, Any]:
    """Studies measurement outcomes across Z, X, and Y measurement bases."""
    try:
        return QuantumResearchLabEngine.run_measurement_basis_study(
            state_type=req.state_type,
            basis=req.basis,
            shots=req.shots,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 8. QUANTUM ALGORITHM PLAYGROUND
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/algorithms/{algorithm}/execute")
async def execute_algorithm(
    algorithm: str,
    req: AlgorithmExecuteRequest,
) -> Dict[str, Any]:
    """Executes landmark quantum algorithms (DJ, BV, Grover, Teleportation, Superdense, QFT, QPE, VQE)."""
    try:
        return QuantumResearchLabEngine.execute_quantum_algorithm(
            algorithm_name=algorithm,
            params=req.params,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 9. RESEARCH EXPERIMENT NOTEBOOK & PERSISTENCE
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/notebook/experiments")
async def list_notebook_experiments() -> List[Dict[str, Any]]:
    """Lists all saved research experiments from immutable disk storage."""
    return QuantumResearchLabEngine.list_research_experiments()


@router.post("/notebook/experiments")
async def save_notebook_experiment(req: NotebookSaveRequest) -> Dict[str, Any]:
    """Saves a research experiment to disk with SHA-256 fingerprint."""
    try:
        return QuantumResearchLabEngine.save_research_experiment(
            title=req.title,
            hypothesis=req.hypothesis,
            experiment_type=req.experiment_type,
            circuit_ops=req.circuit_ops,
            num_qubits=req.num_qubits,
            results_data=req.results_data,
            observations=req.observations,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/notebook/experiments/{experiment_id}")
async def get_notebook_experiment(experiment_id: str) -> Dict[str, Any]:
    """Retrieves a single saved experiment from disk."""
    exp = QuantumResearchLabEngine.get_research_experiment(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found")
    return exp


@router.get("/notebook/reports/{experiment_id}/markdown")
async def get_notebook_report_markdown(experiment_id: str) -> Dict[str, Any]:
    """Generates an academic Markdown report for a saved research experiment."""
    exp = QuantumResearchLabEngine.get_research_experiment(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found")

    md = f"""# QUANTUM ESTATE X — RESEARCH EXPERIMENT REPORT
**Experiment ID:** `{exp['experiment_id']}`  
**Title:** {exp.get('title', 'Quantum Experiment')}  
**Date:** {exp.get('created_at', 'Unknown')}  
**Type:** {exp.get('experiment_type', 'Research Experiment')}  
**SHA-256 Fingerprint:** `{exp.get('reproducibility_hash', 'N/A')}`  
**Qiskit Runtime:** {exp.get('qiskit_version', '2.6.2')} (Qiskit Aer Classical Simulator)  

---

## 1. Scientific Hypothesis
{exp.get('hypothesis', 'No hypothesis recorded.')}

## 2. Circuit Configuration
- **Qubit Count:** {exp.get('num_qubits', 1)}
- **Total Gates Applied:** {len(exp.get('operations', []))}
- **Operations:**
```json
{json.dumps(exp.get('operations', []), indent=2)}
```

## 3. Observations & Analysis
{exp.get('observations', 'No observations recorded.')}

## 4. Execution Results Summary
```json
{json.dumps(exp.get('results', {}), indent=2)}
```
"""
    return {"experiment_id": experiment_id, "markdown_report": md}


# ─────────────────────────────────────────────────────────────────────────────
# 10. BRIDGE: SEND TO QUANTUM EXECUTION STUDIO
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/bridge/send-to-studio")
async def send_to_execution_studio(req: SendToStudioRequest) -> Dict[str, Any]:
    """
    Bridge action: Validates a research circuit configuration and converts it into a genuine
    Quantum Execution Studio execution payload with preserved gates, wires, angles, and depth.
    """
    if req.operations:
        try:
            qc = QuantumResearchLabEngine.build_circuit_from_ops(req.num_qubits, req.num_clbits, req.operations)
            decon = QuantumResearchLabEngine.deconstruct_circuit(qc)
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Incompatible circuit configuration: {str(e)}")

        return {
            "status": "READY_FOR_STUDIO",
            "redirect_url": "/quantum?tab=execution_studio&problem_type=circuit_experiment",
            "studio_params": {
                "problem_type": "circuit_experiment",
                "algorithm": "CIRCUIT",
                "num_qubits": req.num_qubits,
                "num_clbits": req.num_clbits,
                "custom_circuit_ops": req.operations,
                "circuit_depth": decon["depth"],
                "total_gates": decon["total_gates"],
                "qasm2": decon["qasm2"],
                "qasm3": decon["qasm3"],
                "shots": 2048,
                "enable_noise_comparison": True,
            },
            "message": f"Successfully verified and bridged {req.num_qubits}-qubit circuit ({len(req.operations)} operations, depth {decon['depth']}) to Quantum Execution Studio.",
        }

    return {
        "status": "READY_FOR_STUDIO",
        "redirect_url": f"/quantum?tab=execution_studio&preset={req.preset_id}&depth={req.qaoa_depth_p}",
        "studio_params": {
            "problem_type": "industry_preset",
            "preset_id": req.preset_id or "pune_land_portfolio",
            "algorithm": "QAOA",
            "qaoa_depth_p": req.qaoa_depth_p,
            "shots": 2048,
            "optimizer": "COBYLA",
            "enable_noise_comparison": True,
        },
        "message": f"Circuit configuration mapped to Execution Studio preset '{req.preset_id}' with depth p={req.qaoa_depth_p}.",
    }


# ─────────────────────────────────────────────────────────────────────────────
# 11. QUANTUM RESEARCH EXPORT ENDPOINTS
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/gates/catalog/export/csv", summary="Export Quantum Gate Catalog to CSV")
async def export_gates_catalog_csv():
    from backend.app.services.export_service import create_csv_response
    rows = []
    for gid, g in RESEARCH_GATE_CATALOG.items():
        rows.append({
            "gate_id": g.get("id", gid),
            "name": g.get("name", gid),
            "category": g.get("category", "single_qubit"),
            "num_qubits": g.get("num_qubits", 1),
            "is_parameterized": g.get("is_parameterized", False),
            "description": g.get("description", ""),
        })
    return create_csv_response(rows=rows, filename="quantum_gate_catalog.csv")


@router.get("/gates/catalog/export/json", summary="Export Quantum Gate Catalog to JSON")
async def export_gates_catalog_json():
    from backend.app.services.export_service import create_json_response
    return create_json_response(
        data=list(RESEARCH_GATE_CATALOG.values()),
        filename="quantum_gate_catalog.json",
    )


@router.get("/notebook/experiments/export/csv", summary="Export Quantum Research Experiments to CSV")
async def export_research_experiments_csv():
    from backend.app.services.export_service import create_csv_response
    exps = QuantumResearchLabEngine.get_notebook_experiments()
    rows = []
    for e in exps:
        rows.append({
            "id": e.get("id"),
            "title": e.get("title"),
            "timestamp": e.get("timestamp"),
            "author": e.get("author"),
            "operations_count": len(e.get("operations", [])),
            "observations": e.get("observations", ""),
        })
    return create_csv_response(rows=rows, filename="quantum_research_experiments.csv")


@router.get("/notebook/experiments/{id}/export/report", summary="Export Quantum Experiment to Printable HTML Report")
async def export_research_experiment_report(id: str):
    from backend.app.services.export_service import create_html_report_response
    exp = QuantumResearchLabEngine.get_experiment_by_id(id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Research experiment '{id}' not found.")

    ops_rows = []
    for op in exp.get("operations", []):
        ops_rows.append([
            op.get("gate_id", "—"),
            str(op.get("qubit", "—")),
            str(op.get("param", "—")),
        ])

    tables = [{
        "title": "Quantum Circuit Gate Sequence",
        "headers": ["Gate Identifier", "Target Qubit", "Rotation Parameter"],
        "rows": ops_rows or [["No gates recorded", "—", "—"]],
    }]

    metadata = {
        "experiment_id": exp.get("id"),
        "title": exp.get("title"),
        "author": exp.get("author", "Researcher"),
        "timestamp": exp.get("timestamp"),
        "operations_count": len(exp.get("operations", [])),
    }

    return create_html_report_response(
        title=f"Quantum Research Laboratory Dossier — {exp.get('title')}",
        subtitle=f"Experiment ID: {exp.get('id')}",
        metadata=metadata,
        tables=tables,
        notes=exp.get("observations", "No qualitative notes recorded."),
        filename=f"experiment_{id}_report.html",
    )


@router.get("/notebook/experiments/{id}/export/pdf", summary="Export Quantum Experiment to Genuine Binary PDF")
async def export_research_experiment_pdf(id: str):
    from backend.app.services.export_service import create_pdf_response
    exp = QuantumResearchLabEngine.get_experiment_by_id(id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Research experiment '{id}' not found.")

    ops_rows = []
    for op in exp.get("operations", []):
        ops_rows.append([
            op.get("gate_id", "—"),
            str(op.get("qubit", "—")),
            str(op.get("param", "—")),
        ])

    tables = [{
        "title": "Quantum Circuit Gate Sequence",
        "headers": ["Gate Identifier", "Target Qubit", "Rotation Parameter"],
        "rows": ops_rows or [["No gates recorded", "—", "—"]],
    }]

    metadata = {
        "experiment_id": exp.get("id"),
        "title": exp.get("title"),
        "author": exp.get("author", "Researcher"),
        "timestamp": exp.get("timestamp"),
        "operations_count": len(exp.get("operations", [])),
    }

    return create_pdf_response(
        title=f"Quantum Research Laboratory Dossier — {exp.get('title')}",
        subtitle=f"Experiment ID: {exp.get('id')}",
        metadata=metadata,
        tables=tables,
        notes=exp.get("observations", "No qualitative notes recorded."),
        filename=f"experiment_{id}_report.pdf",
    )

