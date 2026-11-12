"""
API routes for quantum optimization and benchmarking.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
from fastapi import APIRouter, HTTPException, Path

from backend.app.models.schemas import (
    BenchmarkComparison,
    CircuitSimulateRequest,
    CircuitSimulateResponse,
    DecoherenceSimulateRequest,
    DensityMatrixAnalyzeRequest,
    EntanglementAnalyzeRequest,
    ErrorCorrectionRequest,
    ExperimentTemplate,
    GateSpec,
    InterferenceSimulateRequest,
    MeasurementExperimentRequest,
    NoiseSimulateRequest,
    OptimizeRequest,
    QAOAResult,
    QuantumChannelRequest,
    QuantumInformationRequest,
    QUBOProblem,
    SolutionDecoding,
    StateEvolutionRequest,
    TomographyRequest,
)
from backend.app.engines.real_estate.land_intelligence import get_all_parcels
from backend.app.engines.quantum_core.portfolio_workflow import (
    LandPortfolioOptimizationRequest,
    QuantumLandPortfolioOptimizer,
)
from backend.app.engines.quantum.qaoa_optimizer import (
    build_qubo_matrix,
    decode_solution,
    qubo_to_qubo_problem,
    run_qaoa,
)
from backend.app.engines.quantum.benchmarking import run_benchmark
from backend.app.engines.quantum.gate_library import (
    get_all_gate_specs,
    get_gate_spec,
)
from backend.app.engines.quantum.circuit_engine import CircuitValidationError
from backend.app.engines.quantum.simulation_engine import simulate_circuit
from backend.app.engines.quantum.experiment_library import (
    get_all_experiments,
    get_experiment_by_id,
)
from backend.app.engines.quantum.state_evolution import simulate_state_evolution
from backend.app.engines.quantum.density_matrix import analyze_density_matrix, DensityMatrixValidationError
from backend.app.engines.quantum.measurement_theory import execute_measurement_experiment
from backend.app.engines.quantum.interference import simulate_mach_zehnder
from backend.app.engines.quantum.quantum_information import analyze_quantum_information
from backend.app.engines.quantum.entanglement_analysis import analyze_entanglement_state
from backend.app.engines.quantum.noise_models import simulate_noisy_circuit
from backend.app.engines.quantum.decoherence import simulate_decoherence_trajectory
from backend.app.engines.quantum.error_correction import (
    simulate_3qubit_bit_flip_code,
    simulate_3qubit_phase_flip_code,
)
from backend.app.engines.quantum.quantum_channels import apply_quantum_channel
from backend.app.engines.quantum.tomography import perform_single_qubit_tomography

router = APIRouter(prefix="/api/quantum", tags=["Quantum Computing & Optimization"])


# ═══════════════════════════════════════════════════════════════════════
# 1. PHASE 02: QUANTUM COMPUTING FOUNDATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/gates",
    response_model=List[GateSpec],
    summary="Get library of supported quantum gates",
    description="Returns mathematical matrices, LaTeX representations, and metadata for single and multi-qubit gates.",
)
async def list_quantum_gates() -> List[Dict[str, Any]]:
    """Return all registered quantum gates."""
    return get_all_gate_specs()


@router.get(
    "/gates/{gate_id}",
    response_model=GateSpec,
    summary="Get specification for a single quantum gate",
    description="Returns unitary matrix and physical action for a single gate by ID (e.g. 'H', 'CX', 'RX').",
)
async def get_quantum_gate(
    gate_id: str = Path(..., description="Unique gate symbol (e.g. 'H', 'CX', 'RZ')"),
) -> Dict[str, Any]:
    """Return specification for a single gate."""
    spec = get_gate_spec(gate_id)
    if not spec:
        raise HTTPException(status_code=404, detail=f"Quantum gate '{gate_id}' not found in gate library.")
    return spec


@router.post(
    "/circuit/simulate",
    response_model=CircuitSimulateResponse,
    summary="Simulate quantum circuit on Qiskit Aer",
    description=(
        "Executes a user-defined circuit on Qiskit Aer. Returns full complex statevector amplitudes, "
        "shot-based measurement counts, and scientifically accurate per-qubit reduced density matrices & Bloch vectors."
    ),
)
async def simulate_user_circuit(
    req: CircuitSimulateRequest,
) -> Dict[str, Any]:
    """Execute quantum circuit and return statevector and measurements."""
    try:
        raw_ops = [op.model_dump() for op in req.operations]
        result = simulate_circuit(
            num_qubits=req.num_qubits,
            operations=raw_ops,
            shots=req.shots,
        )
        return result
    except CircuitValidationError as cve:
        raise HTTPException(status_code=422, detail=str(cve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Quantum simulation error: {str(exc)}")


@router.get(
    "/experiments",
    response_model=List[ExperimentTemplate],
    summary="List pre-loaded reproducible quantum experiments",
    description="Returns catalog of 10 verified experiments including Bell states, GHZ state, interference, and teleportation.",
)
async def list_quantum_experiments() -> List[Dict[str, Any]]:
    """Return catalog of pre-loaded experiments."""
    return get_all_experiments()


@router.get(
    "/experiments/{exp_id}",
    response_model=ExperimentTemplate,
    summary="Get single experiment details and circuit",
    description="Returns the circuit operations, mathematical formula, and expected state for a given experiment ID.",
)
async def get_quantum_experiment(
    exp_id: str = Path(..., description="Experiment identifier (e.g. 'exp_bell_phi_plus')"),
) -> Dict[str, Any]:
    """Return a single experiment by ID."""
    exp = get_experiment_by_id(exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{exp_id}' not found.")
    return exp


# ═══════════════════════════════════════════════════════════════════════
# 2. PHASE 03: ADVANCED QUANTUM MECHANICS & RESEARCH LAB ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════

@router.post(
    "/evolution/simulate",
    summary="Simulate continuous Hamiltonian quantum state evolution",
    description="Calculates |ψ(t)⟩ = exp(-iHt/ℏ)|ψ(0)⟩ for Pauli, Ising, Exchange, and Heisenberg Hamiltonians.",
)
async def simulate_evolution_endpoint(req: StateEvolutionRequest) -> Dict[str, Any]:
    try:
        return simulate_state_evolution(
            hamiltonian_type=req.hamiltonian_type,
            initial_state_name=req.initial_state_name,
            omega=req.omega,
            b_field=req.b_field,
            j_coupling=req.j_coupling,
            total_time=req.total_time,
            num_steps=req.num_steps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Evolution simulation error: {str(exc)}")


@router.post(
    "/density/analyze",
    summary="Validate and analyze density matrix spectral properties",
    description="Checks Hermiticity, unit trace, positive semidefiniteness, purity Tr(ρ²), and subsystem partial trace.",
)
async def analyze_density_matrix_endpoint(req: DensityMatrixAnalyzeRequest) -> Dict[str, Any]:
    try:
        return analyze_density_matrix(matrix_data=req.matrix_data, preset=req.preset)
    except DensityMatrixValidationError as dve:
        raise HTTPException(status_code=422, detail=str(dve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Density matrix analysis error: {str(exc)}")


@router.post(
    "/measurement/execute",
    summary="Execute projective quantum measurement and state collapse",
    description="Simulates measurement in Z, X, or Y basis with theoretical Born probabilities and collapsed post-measurement state.",
)
async def execute_measurement_endpoint(req: MeasurementExperimentRequest) -> Dict[str, Any]:
    try:
        raw_ops = [op.model_dump() for op in req.operations]
        return execute_measurement_experiment(
            circuit_ops=raw_ops,
            num_qubits=req.num_qubits,
            basis=req.basis,
            shots=req.shots,
            simulate_collapse_outcome=req.simulate_collapse_outcome,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Measurement error: {str(exc)}")


@router.post(
    "/interference/simulate",
    summary="Simulate Mach-Zehnder wave interference",
    description="Calculates constructive/destructive wave interference, continuous phase sweep fringes, and classical contrast.",
)
async def simulate_interference_endpoint(req: InterferenceSimulateRequest) -> Dict[str, Any]:
    try:
        return simulate_mach_zehnder(
            phase_theta=req.phase_theta,
            shots=req.shots,
            include_sweep=req.include_sweep,
            sweep_steps=req.sweep_steps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Interference simulation error: {str(exc)}")


@router.post(
    "/information/analyze",
    summary="Compute Von Neumann entropy, quantum fidelity, and trace distance",
    description="Calculates S(ρ), Tr(ρ²), classical Shannon entropy, Jozsa fidelity, and verifies Fuchs-van de Graaf inequality bounds.",
)
async def analyze_information_endpoint(req: QuantumInformationRequest) -> Dict[str, Any]:
    try:
        return analyze_quantum_information(
            state_a_preset=req.state_a_preset,
            state_b_preset=req.state_b_preset,
            custom_state_a=req.custom_state_a,
            custom_state_b=req.custom_state_b,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Quantum information error: {str(exc)}")


@router.post(
    "/entanglement/analyze",
    summary="Advanced entanglement analysis: Schmidt decomposition, concurrence, and PPT negativity",
    description="Calculates Schmidt rank/coefficients, Wootters' concurrence C(ρ), and Peres-Horodecki PPT negativity.",
)
async def analyze_entanglement_endpoint(req: EntanglementAnalyzeRequest) -> Dict[str, Any]:
    try:
        return analyze_entanglement_state(
            preset=req.preset,
            werner_parameter_p=req.werner_parameter_p,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Entanglement analysis error: {str(exc)}")


@router.post(
    "/noise/simulate",
    summary="Simulate quantum circuit under Qiskit Aer noise models",
    description="Compares ideal vs. noisy circuit execution side-by-side for depolarizing, amplitude damping, phase damping, and thermal noise.",
)
async def simulate_noise_endpoint(req: NoiseSimulateRequest) -> Dict[str, Any]:
    try:
        raw_ops = [op.model_dump() for op in req.operations]
        return simulate_noisy_circuit(
            circuit_ops=raw_ops,
            num_qubits=req.num_qubits,
            noise_type=req.noise_type,
            error_prob=req.error_prob,
            gamma=req.gamma,
            lambda_param=req.lambda_param,
            shots=req.shots,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Noise simulation error: {str(exc)}")


@router.post(
    "/decoherence/simulate",
    summary="Simulate T1 relaxation and T2 dephasing trajectory",
    description="Calculates continuous time-series evolution of the Bloch vector, purity decay, and von Neumann entropy.",
)
async def simulate_decoherence_endpoint(req: DecoherenceSimulateRequest) -> Dict[str, Any]:
    try:
        return simulate_decoherence_trajectory(
            initial_state_name=req.initial_state_name,
            t1_us=req.t1_us,
            t2_us=req.t2_us,
            total_time_us=req.total_time_us,
            num_steps=req.num_steps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Decoherence simulation error: {str(exc)}")


@router.post(
    "/error-correction/execute",
    summary="Execute 3-qubit bit-flip or phase-flip quantum error correction",
    description="Demonstrates non-local stabilizer encoding, error injection, syndrome diagnosis, and coherent state recovery.",
)
async def execute_error_correction_endpoint(req: ErrorCorrectionRequest) -> Dict[str, Any]:
    try:
        if req.code_type.lower() == "phase_flip":
            return simulate_3qubit_phase_flip_code(
                initial_state_theta=req.initial_state_theta,
                error_qubit=req.error_qubit,
                shots=req.shots,
            )
        else:
            return simulate_3qubit_bit_flip_code(
                initial_state_theta=req.initial_state_theta,
                error_qubit=req.error_qubit,
                shots=req.shots,
            )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error correction error: {str(exc)}")


@router.post(
    "/channel/apply",
    summary="Apply completely positive trace-preserving (CPTP) quantum channel",
    description="Calculates Kraus representation output, verifies completeness Σ E_k† E_k = I, and calculates output purity and fidelity.",
)
async def apply_channel_endpoint(req: QuantumChannelRequest) -> Dict[str, Any]:
    try:
        return apply_quantum_channel(
            channel_type=req.channel_type,
            input_state_preset=req.input_state_preset,
            param_p=req.param_p,
            gamma=req.gamma,
            lambda_param=req.lambda_param,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Quantum channel error: {str(exc)}")


@router.post(
    "/tomography/reconstruct",
    summary="Reconstruct quantum state from Pauli basis measurements",
    description="Performs state tomography via ⟨σ_x⟩, ⟨σ_y⟩, ⟨σ_z⟩ measurements, reconstructs density matrix, and computes fidelity.",
)
async def reconstruct_tomography_endpoint(req: TomographyRequest) -> Dict[str, Any]:
    try:
        raw_ops = [op.model_dump() for op in req.operations]
        return perform_single_qubit_tomography(circuit_ops=raw_ops, shots=req.shots)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Tomography error: {str(exc)}")


# ═══════════════════════════════════════════════════════════════════════
# 3. EXISTING QAOA REAL ESTATE OPTIMIZATION ENDPOINTS (PRESERVED)
# ═══════════════════════════════════════════════════════════════════════


@router.post(
    "/optimize",
    summary="Run QAOA optimization on parcel portfolio",
    description=(
        "Formulates the parcel selection QUBO and solves it with QAOA. "
        "Returns optimal bitstring, decoded portfolio, and QUBO details."
    ),
)
async def optimize_portfolio(
    req: OptimizeRequest,
) -> dict:
    """
    Run QAOA-based portfolio optimization.

    Steps:
    1. Fetch parcels within budget
    2. Build QUBO matrix
    3. Run QAOA
    4. Decode solution
    """
    parcels = get_all_parcels()
    if req.max_parcels:
        parcels = parcels[: req.max_parcels]

    Q, offset, var_names = build_qubo_matrix(
        parcels,
        req.budget_crore,
        lambda1=req.lambda_budget,
        lambda2=req.lambda_risk,
    )
    qubo_problem = qubo_to_qubo_problem(Q, offset, var_names)
    qaoa_result = run_qaoa(Q, p=req.qaoa_p, shots=req.qaoa_shots)
    decoded = decode_solution(qaoa_result.optimal_bitstring, parcels, req.budget_crore)

    return {
        "qaoa_result": qaoa_result,
        "qubo_formulation": qubo_problem,
        "decoded_solution": decoded,
        "budget_crore": req.budget_crore,
    }


@router.get(
    "/benchmark/{budget_crore}",
    response_model=BenchmarkComparison,
    summary="Run full QAOA vs Classical benchmark",
    description=(
        "Runs QAOA, brute-force, and simulated annealing on the same "
        "QUBO instance and returns comparative metrics."
    ),
)
async def benchmark(
    budget_crore: float = Path(..., gt=0, description="Total budget in ₹ Crore"),
) -> BenchmarkComparison:
    """Run the full benchmark suite."""
    parcels = get_all_parcels()
    comparison, _ = run_benchmark(parcels, budget_crore)
    return comparison


@router.post(
    "/portfolio/optimize",
    summary="Execute Interactive Quantum Land Portfolio Optimization",
    description="Accepts user-specified candidate parcels (as string IDs, full objects, or empty for all), budget cap, and incompatibility exclusions to solve via QAOA & classical baselines on Aer simulator.",
)
async def optimize_portfolio_interactive(
    req: LandPortfolioOptimizationRequest,
) -> Dict[str, Any]:
    """Execute Interactive Land Portfolio Optimization workflow."""
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)
    return res.model_dump()


# ═══════════════════════════════════════════════════════════════════════
# MODULE EXPORTS: QUANTUM BENCHMARK & OPTIMIZATION
# ═══════════════════════════════════════════════════════════════════════

@router.get(
    "/benchmark/{budget_crore}/export/csv",
    summary="Export Benchmark Comparison to CSV",
)
async def export_benchmark_csv(
    budget_crore: float = Path(..., gt=0, description="Budget in ₹ Crore"),
):
    from backend.app.services.export_service import create_csv_response
    parcels = get_all_parcels()
    comparison, _ = run_benchmark(parcels, budget_crore)

    rows = []
    # QAOA row
    q = comparison.qaoa_result
    qd = comparison.qaoa_decoded
    rows.append({
        "solver": "QAOA (Qiskit Aer)",
        "solver_type": "QUANTUM",
        "runtime_ms": q.execution_time_ms,
        "optimal_value": q.optimal_value,
        "optimal_bitstring": q.optimal_bitstring,
        "circuit_depth": q.circuit_depth,
        "num_qubits": q.num_qubits,
        "total_cost_crore": qd.total_cost_crore,
        "total_utility": qd.total_utility,
        "is_budget_compliant": qd.budget_compliant,
        "selected_parcels": "; ".join(qd.selected_parcels),
        "approximation_ratio": comparison.approximation_ratio,
    })

    # Classical baselines
    cd = comparison.classical_decoded
    for c in comparison.classical_results:
        rows.append({
            "solver": c.method.title(),
            "solver_type": "CLASSICAL",
            "runtime_ms": c.execution_time_ms,
            "optimal_value": c.optimal_value,
            "optimal_bitstring": c.optimal_solution,
            "circuit_depth": 0,
            "num_qubits": 0,
            "total_cost_crore": cd.total_cost_crore if "brute" in c.method else 0.0,
            "total_utility": cd.total_utility if "brute" in c.method else 0.0,
            "is_budget_compliant": cd.budget_compliant,
            "selected_parcels": "; ".join(cd.selected_parcels),
            "approximation_ratio": 1.0 if "brute" in c.method else 0.0,
        })

    return create_csv_response(
        rows=rows,
        filename=f"quantum_benchmark_{budget_crore:.0f}cr.csv",
    )


@router.get(
    "/benchmark/{budget_crore}/export/json",
    summary="Export Benchmark Comparison to JSON",
)
async def export_benchmark_json(
    budget_crore: float = Path(..., gt=0, description="Budget in ₹ Crore"),
):
    from backend.app.services.export_service import create_json_response
    parcels = get_all_parcels()
    comparison, _ = run_benchmark(parcels, budget_crore)
    return create_json_response(
        data=comparison.model_dump(),
        filename=f"quantum_benchmark_{budget_crore:.0f}cr.json",
    )


@router.get(
    "/benchmark/{budget_crore}/export/report",
    summary="Export Benchmark Comparison to Printable HTML Dossier",
)
async def export_benchmark_report(
    budget_crore: float = Path(..., gt=0, description="Budget in ₹ Crore"),
):
    from backend.app.services.export_service import create_html_report_response
    parcels = get_all_parcels()
    comparison, _ = run_benchmark(parcels, budget_crore)

    q = comparison.qaoa_result
    qd = comparison.qaoa_decoded
    cd = comparison.classical_decoded

    table_rows = [
        [
            "QAOA (Qiskit Aer)",
            "QUANTUM",
            f"{q.execution_time_ms:.1f} ms",
            f"₹{qd.total_cost_crore:.2f} Cr",
            f"{qd.total_utility:.2f}",
            f"{comparison.approximation_ratio:.3f}",
            ", ".join(qd.selected_parcels),
            "YES" if qd.budget_compliant else "NO",
        ]
    ]

    for c in comparison.classical_results:
        table_rows.append([
            c.method.title(),
            "CLASSICAL",
            f"{c.execution_time_ms:.1f} ms",
            f"₹{cd.total_cost_crore:.2f} Cr" if "brute" in c.method else "—",
            f"{cd.total_utility:.2f}" if "brute" in c.method else "—",
            "1.000" if "brute" in c.method else "—",
            ", ".join(cd.selected_parcels) if "brute" in c.method else "—",
            "YES" if cd.budget_compliant else "NO",
        ])

    tables = [{
        "title": "Quantum vs. Classical Solver Performance Comparison",
        "headers": ["Algorithm", "Type", "Runtime", "Total Cost", "Utility Score", "Approx Ratio", "Selected Parcels", "Budget Compliant"],
        "rows": table_rows,
    }]

    metadata = {
        "budget_crore": f"₹{budget_crore:.2f} Cr",
        "parcels_evaluated": len(parcels),
        "approximation_ratio": f"{comparison.approximation_ratio:.3f}",
        "budget_compliance": "COMPLIANT" if comparison.budget_compliance else "EXCEEDED",
    }

    notes = (
        f"Benchmark executed across {len(parcels)} candidate parcels with budget cap ₹{budget_crore:.2f} Cr. "
        f"QAOA achieved approximation ratio of {comparison.approximation_ratio:.3f} relative to exact classical solver."
    )

    return create_html_report_response(
        title="Quantum Solver Benchmark Audit Dossier",
        subtitle=f"Comparative Performance Analysis at ₹{budget_crore:.2f} Cr Budget",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"benchmark_report_{budget_crore:.0f}cr.html",
    )


@router.get(
    "/benchmark/{budget_crore}/export/pdf",
    summary="Export Quantum Benchmark Results to Genuine Binary PDF",
)
async def export_quantum_benchmark_pdf(
    budget_crore: float = Path(..., gt=0, le=50000),
):
    from backend.app.services.export_service import create_pdf_response
    parcels = get_all_parcels()
    comparison, _ = run_benchmark(parcels, budget_crore)

    q = comparison.qaoa_result
    qd = comparison.qaoa_decoded
    cd = comparison.classical_decoded

    table_rows = [
        [
            "QAOA (Qiskit Aer)",
            "QUANTUM",
            f"{q.execution_time_ms:.1f} ms",
            f"₹{qd.total_cost_crore:.2f} Cr",
            f"{qd.total_utility:.2f}",
            f"{comparison.approximation_ratio:.3f}",
            ", ".join(qd.selected_parcels),
            "YES" if qd.budget_compliant else "NO",
        ]
    ]

    for c in comparison.classical_results:
        table_rows.append([
            c.method.title(),
            "CLASSICAL",
            f"{c.execution_time_ms:.1f} ms",
            f"₹{cd.total_cost_crore:.2f} Cr" if "brute" in c.method else "—",
            f"{cd.total_utility:.2f}" if "brute" in c.method else "—",
            "1.000" if "brute" in c.method else "—",
            ", ".join(cd.selected_parcels) if "brute" in c.method else "—",
            "YES" if cd.budget_compliant else "NO",
        ])

    tables = [{
        "title": "Quantum vs. Classical Solver Performance Comparison",
        "headers": ["Algorithm", "Type", "Runtime", "Total Cost", "Utility Score", "Approx Ratio", "Selected Parcels", "Budget Compliant"],
        "rows": table_rows,
    }]

    metadata = {
        "budget_crore": f"₹{budget_crore:.2f} Cr",
        "parcels_evaluated": len(parcels),
        "approximation_ratio": f"{comparison.approximation_ratio:.3f}",
        "budget_compliance": "COMPLIANT" if comparison.budget_compliance else "EXCEEDED",
    }

    notes = (
        f"Benchmark executed across {len(parcels)} candidate parcels with budget cap ₹{budget_crore:.2f} Cr. "
        f"QAOA achieved approximation ratio of {comparison.approximation_ratio:.3f} relative to exact classical solver."
    )

    return create_pdf_response(
        title="Quantum Solver Benchmark Audit Dossier",
        subtitle=f"Comparative Performance Analysis at ₹{budget_crore:.2f} Cr Budget",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"benchmark_report_{budget_crore:.0f}cr.pdf",
    )


@router.post(
    "/portfolio/optimize/export/csv",
    summary="Export Interactive Optimization Results to CSV",
)
async def export_portfolio_optimization_csv(
    req: LandPortfolioOptimizationRequest,
):
    from backend.app.services.export_service import create_csv_response
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)

    rows = []
    # QAOA row
    q_sol = res.qaoa_solution
    rows.append({
        "workflow_id": res.workflow_id,
        "solver": "QAOA (Qiskit Aer)",
        "solver_type": "QUANTUM",
        "total_cost_crore": q_sol.total_cost_crore,
        "total_expected_return_crore": q_sol.total_expected_return_crore,
        "net_profit_crore": q_sol.net_profit_crore,
        "roi_percent": q_sol.roi_percent,
        "budget_utilized_percent": q_sol.budget_utilized_percent,
        "is_feasible": q_sol.is_budget_feasible and q_sol.is_incompatibility_feasible,
        "selected_parcels": "; ".join(p.name for p in q_sol.selected_parcels),
    })

    # Classical comparisons
    for c in res.classical_comparisons:
        net_profit = round(c.total_return_crore - c.total_cost_crore, 2)
        roi = round((net_profit / c.total_cost_crore) * 100.0, 1) if c.total_cost_crore > 0 else 0.0
        budget_pct = round((c.total_cost_crore / req.budget_crore) * 100.0, 1)
        rows.append({
            "workflow_id": res.workflow_id,
            "solver": c.solver_name,
            "solver_type": c.solver_type,
            "total_cost_crore": c.total_cost_crore,
            "total_expected_return_crore": c.total_return_crore,
            "net_profit_crore": net_profit,
            "roi_percent": roi,
            "budget_utilized_percent": budget_pct,
            "is_feasible": c.is_feasible,
            "selected_parcels": "; ".join(c.selected_parcel_names),
        })

    return create_csv_response(
        rows=rows,
        filename=f"portfolio_optimization_{res.workflow_id}.csv",
    )


@router.post(
    "/portfolio/optimize/export/report",
    summary="Export Interactive Optimization Results to Printable HTML Dossier",
)
async def export_portfolio_optimization_report(
    req: LandPortfolioOptimizationRequest,
):
    from backend.app.services.export_service import create_html_report_response
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)

    q_sol = res.qaoa_solution
    table_rows = [
        [
            "QAOA (Qiskit Aer)",
            "QUANTUM",
            f"₹{q_sol.total_cost_crore:.2f} Cr",
            f"₹{q_sol.total_expected_return_crore:.2f} Cr",
            f"{q_sol.roi_percent:.1f}%",
            f"{q_sol.budget_utilized_percent:.1f}%",
            ", ".join(p.name for p in q_sol.selected_parcels),
            "YES" if (q_sol.is_budget_feasible and q_sol.is_incompatibility_feasible) else "NO",
        ]
    ]

    for c in res.classical_comparisons:
        roi = round(((c.total_return_crore - c.total_cost_crore) / c.total_cost_crore) * 100.0, 1) if c.total_cost_crore > 0 else 0.0
        budget_pct = round((c.total_cost_crore / req.budget_crore) * 100.0, 1)
        table_rows.append([
            c.solver_name,
            c.solver_type,
            f"₹{c.total_cost_crore:.2f} Cr",
            f"₹{c.total_return_crore:.2f} Cr",
            f"{roi:.1f}%",
            f"{budget_pct:.1f}%",
            ", ".join(c.selected_parcel_names),
            "YES" if c.is_feasible else "NO",
        ])

    tables = [{
        "title": "Quantum vs Classical Portfolio Allocation Comparison",
        "headers": ["Algorithm", "Type", "Cost", "Return", "ROI", "Budget %", "Selected Parcels", "Feasible"],
        "rows": table_rows,
    }]

    metadata = {
        "workflow_id": res.workflow_id,
        "parcels_evaluated": res.input_summary.get("parcels_evaluated", 0),
        "budget_cap": f"₹{req.budget_crore:.2f} Cr",
        "qaoa_depth_p": req.qaoa_depth_p,
        "reproducibility_hash": res.reproducibility_hash[:16] + "...",
    }

    notes = (
        f"Workflow {res.workflow_id} evaluated {res.input_summary.get('parcels_evaluated', 0)} candidate parcels. "
        f"QAOA circuit executed p={req.qaoa_depth_p} with {req.qaoa_shots} shots. "
        f"Budget feasible: {q_sol.is_budget_feasible}. Incompatibility constraints respected: {q_sol.is_incompatibility_feasible}."
    )

    return create_html_report_response(
        title="Quantum Land Portfolio Optimization Dossier",
        subtitle=f"Workflow {res.workflow_id} Evaluation",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"portfolio_optimization_{res.workflow_id}.html",
    )


@router.post(
    "/portfolio/optimize/export/json",
    summary="Export Interactive Optimization Results to JSON",
)
async def export_portfolio_optimization_json(
    req: LandPortfolioOptimizationRequest,
):
    from backend.app.services.export_service import create_json_response
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)
    return create_json_response(
        data=res.model_dump(),
        filename=f"portfolio_optimization_{res.workflow_id}.json",
    )


@router.post(
    "/portfolio/optimize/export/pdf",
    summary="Export Interactive Optimization Results to Genuine Binary PDF",
)
async def export_portfolio_optimization_pdf(
    req: LandPortfolioOptimizationRequest,
):
    from backend.app.services.export_service import create_pdf_response
    res = QuantumLandPortfolioOptimizer.execute_workflow(req)

    q_sol = res.qaoa_solution
    table_rows = [
        [
            "QAOA (Qiskit Aer)",
            "QUANTUM",
            f"₹{q_sol.total_cost_crore:.2f} Cr",
            f"₹{q_sol.total_expected_return_crore:.2f} Cr",
            f"{q_sol.roi_percent:.1f}%",
            f"{q_sol.budget_utilized_percent:.1f}%",
            ", ".join(p.name for p in q_sol.selected_parcels),
            "YES" if (q_sol.is_budget_feasible and q_sol.is_incompatibility_feasible) else "NO",
        ]
    ]

    for c in res.classical_comparisons:
        roi = round(((c.total_return_crore - c.total_cost_crore) / c.total_cost_crore) * 100.0, 1) if c.total_cost_crore > 0 else 0.0
        budget_pct = round((c.total_cost_crore / req.budget_crore) * 100.0, 1)
        table_rows.append([
            c.solver_name,
            c.solver_type,
            f"₹{c.total_cost_crore:.2f} Cr",
            f"₹{c.total_return_crore:.2f} Cr",
            f"{roi:.1f}%",
            f"{budget_pct:.1f}%",
            ", ".join(c.selected_parcel_names),
            "YES" if c.is_feasible else "NO",
        ])

    tables = [{
        "title": "Quantum vs Classical Portfolio Allocation Comparison",
        "headers": ["Algorithm", "Type", "Cost", "Return", "ROI", "Budget %", "Selected Parcels", "Feasible"],
        "rows": table_rows,
    }]

    metadata = {
        "workflow_id": res.workflow_id,
        "parcels_evaluated": res.input_summary.get("parcels_evaluated", 0),
        "budget_cap": f"₹{req.budget_crore:.2f} Cr",
        "qaoa_depth_p": req.qaoa_depth_p,
        "reproducibility_hash": res.reproducibility_hash[:16] + "...",
    }

    notes = (
        f"Workflow {res.workflow_id} evaluated {res.input_summary.get('parcels_evaluated', 0)} candidate parcels. "
        f"QAOA circuit executed p={req.qaoa_depth_p} with {req.qaoa_shots} shots. "
        f"Budget feasible: {q_sol.is_budget_feasible}. Incompatibility constraints respected: {q_sol.is_incompatibility_feasible}."
    )

    return create_pdf_response(
        title="Quantum Land Portfolio Optimization Dossier",
        subtitle=f"Workflow {res.workflow_id} Evaluation",
        metadata=metadata,
        tables=tables,
        notes=notes,
        filename=f"portfolio_optimization_{res.workflow_id}.pdf",
    )


# ═══════════════════════════════════════════════════════════════════════
# 4. QUANTUM FACILITY LOCATION & RESOURCE ALLOCATION OPTIMIZATION
# ═══════════════════════════════════════════════════════════════════════

from backend.app.engines.quantum_core.facility_location_workflow import (
    FacilityLocationCandidateInput,
    FacilityLocationDemandInput,
    FacilityLocationOptimizationRequest,
    FacilityLocationOptimizationResponse,
    QuantumFacilityLocationOptimizer,
)
from backend.app.engines.quantum_core.resource_allocation_workflow import (
    ResourceAllocationTaskInput,
    ResourceAllocationResourceInput,
    ResourceAllocationOptimizationRequest,
    ResourceAllocationOptimizationResponse,
    QuantumResourceAllocationOptimizer,
)
from backend.app.engines.quantum_core.experiment_registry import QuantumExperimentRegistry
from pydantic import BaseModel, Field


class QuantumSolverComparisonRequest(BaseModel):
    problem_type: str = Field(default="facility_location", description="'facility_location', 'resource_allocation', or 'portfolio'")
    parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Problem-specific inputs")
    qaoa_depth_p: int = Field(default=1, ge=1, le=5, description="QAOA circuit depth")
    shots: int = Field(default=2048, ge=100, le=10000, description="Measurement shots")
    seed: int = Field(default=42, description="Random seed")

QuantumSolverComparisonRequest.model_rebuild()


@router.post(
    "/optimization/facility-location",
    response_model=FacilityLocationOptimizationResponse,
    summary="Execute Quantum Facility Location Optimization",
    description=(
        "Solves P-Median spatial facility location using QAOA (Qiskit Aer CPU simulation) "
        "and classical baselines (Exact Brute Force, SciPy HiGHS MILP, Simulated Annealing). "
        "Strictly validates all candidate sites, demand coordinates, and bounds."
    ),
)
async def optimize_facility_location_endpoint(
    req: FacilityLocationOptimizationRequest,
) -> FacilityLocationOptimizationResponse:
    """Execute multi-facility spatial location optimization with 4-way solver benchmark."""
    try:
        return QuantumFacilityLocationOptimizer.execute(req)
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Facility location optimization failed: {exc}")


@router.post(
    "/optimization/resource-allocation",
    response_model=ResourceAllocationOptimizationResponse,
    summary="Execute Quantum Construction Resource Allocation Optimization",
    description=(
        "Solves multi-project capital equipment and task scheduling using QAOA (Aer CPU simulation) "
        "and classical baselines (Exact Brute Force, SciPy HiGHS MILP, Simulated Annealing). "
        "Strictly validates task demands, resource capacities, and variable bounds."
    ),
)
async def optimize_resource_allocation_endpoint(
    req: ResourceAllocationOptimizationRequest,
) -> ResourceAllocationOptimizationResponse:
    """Execute resource scheduling optimization with 4-way solver benchmark."""
    try:
        return QuantumResourceAllocationOptimizer.execute(req)
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Resource allocation optimization failed: {exc}")


@router.post(
    "/optimization/solver-comparison",
    summary="Execute Unified 4-Way Multi-Solver Benchmark",
    description="Benchmarks QAOA on Qiskit Aer vs Exact Classical vs SciPy HiGHS MILP vs Simulated Annealing.",
)
async def run_solver_comparison(
    req: QuantumSolverComparisonRequest,
) -> Dict[str, Any]:
    """Runs a 4-way solver benchmark on the requested problem type."""
    ptype = req.problem_type.lower()

    if ptype == "facility_location":
        params = req.parameters or {}
        raw_cands = params.get("candidate_facilities")
        raw_demands = params.get("demand_points")

        if not raw_cands or not raw_demands:
            # Default Pune regional infrastructure scenario
            cands = [
                FacilityLocationCandidateInput(id="c1", name="Baner Hub", lat=18.5590, lng=73.7868, opening_cost=25.0),
                FacilityLocationCandidateInput(id="c2", name="Wakad Depot", lat=18.5987, lng=73.7634, opening_cost=20.0),
                FacilityLocationCandidateInput(id="c3", name="Hinjewadi Supercenter", lat=18.5913, lng=73.7389, opening_cost=28.0),
                FacilityLocationCandidateInput(id="c4", name="PCMC Logistics Center", lat=18.6275, lng=73.8131, opening_cost=22.0),
            ]
            demands = [
                FacilityLocationDemandInput(id="d1", name="Aundh Commercial", lat=18.5626, lng=73.8087, demand=2.5),
                FacilityLocationDemandInput(id="d2", name="Balewadi High St", lat=18.5756, lng=73.7712, demand=3.0),
                FacilityLocationDemandInput(id="d3", name="Pimple Saudagar", lat=18.5987, lng=73.7997, demand=2.0),
                FacilityLocationDemandInput(id="d4", name="Tathawade Junction", lat=18.6186, lng=73.7538, demand=1.8),
            ]
            k = int(params.get("max_facilities_to_open", 2))
        else:
            cands = [FacilityLocationCandidateInput(**c) for c in raw_cands]
            demands = [FacilityLocationDemandInput(**d) for d in raw_demands]
            k = int(params.get("max_facilities_to_open", 2))

        fac_req = FacilityLocationOptimizationRequest(
            candidate_facilities=cands,
            demand_points=demands,
            max_facilities_to_open=k,
            qaoa_depth_p=req.qaoa_depth_p,
            shots=req.shots,
            seed=req.seed,
        )
        res = QuantumFacilityLocationOptimizer.execute(fac_req)
        return res.model_dump()

    elif ptype == "resource_allocation":
        params = req.parameters or {}
        raw_tasks = params.get("tasks")
        raw_res = params.get("resources")

        if not raw_tasks or not raw_res:
            tasks = [
                ResourceAllocationTaskInput(id="t1", name="Piling Core Wall", required_skill="piling", duration_hours=8.0, priority_weight=3.0),
                ResourceAllocationTaskInput(id="t2", name="Tower Crane Erection", required_skill="crane", duration_hours=6.0, priority_weight=2.5),
                ResourceAllocationTaskInput(id="t3", name="Excavation Zone B", required_skill="excavator", duration_hours=5.0, priority_weight=1.5),
            ]
            resources = [
                ResourceAllocationResourceInput(id="r1", name="Bauer BG-30 Rig", skill="piling", hourly_rate=2500.0, capacity_hours=10.0),
                ResourceAllocationResourceInput(id="r2", name="Liebherr 280-EC Crane", skill="crane", hourly_rate=3200.0, capacity_hours=10.0),
                ResourceAllocationResourceInput(id="r3", name="Komatsu PC-210 Digger", skill="excavator", hourly_rate=1800.0, capacity_hours=10.0),
            ]
        else:
            tasks = [ResourceAllocationTaskInput(**t) for t in raw_tasks]
            resources = [ResourceAllocationResourceInput(**r) for r in raw_res]

        alloc_req = ResourceAllocationOptimizationRequest(
            tasks=tasks,
            resources=resources,
            qaoa_depth_p=req.qaoa_depth_p,
            shots=req.shots,
            seed=req.seed,
        )
        res = QuantumResourceAllocationOptimizer.execute(alloc_req)
        return res.model_dump()

    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported problem_type '{ptype}'. Supported: 'facility_location', 'resource_allocation'",
        )


@router.get(
    "/optimization/experiments",
    summary="List Persisted Optimization Experiments",
    description="Retrieves persisted QAOA, MILP, and classical optimization runs from SQLite and memory ledger.",
)
async def list_optimization_experiments(limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve historical optimization experiments."""
    records = QuantumExperimentRegistry.list_experiments(limit=limit)
    return [r.model_dump() for r in records]


@router.get(
    "/optimization/experiments/{experiment_id}",
    summary="Get Specific Optimization Experiment Details",
)
async def get_optimization_experiment(experiment_id: str = Path(...)) -> Dict[str, Any]:
    """Retrieve full experiment details and solver breakdown."""
    exp = QuantumExperimentRegistry.get_experiment(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")
    return exp


@router.get(
    "/optimization/experiments/{experiment_id}/export/json",
    summary="Export Experiment Report to JSON",
)
async def export_optimization_experiment_json(experiment_id: str = Path(...)):
    """Export single experiment JSON."""
    from backend.app.services.export_service import create_json_response
    exp = QuantumExperimentRegistry.get_experiment(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")
    return create_json_response(data=exp, filename=f"experiment_{experiment_id}.json")


@router.get(
    "/optimization/experiments/{experiment_id}/export/csv",
    summary="Export Experiment Solver Table to CSV",
)
async def export_optimization_experiment_csv(experiment_id: str = Path(...)):
    """Export experiment solver table to CSV."""
    from backend.app.services.export_service import create_csv_response
    exp = QuantumExperimentRegistry.get_experiment(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail=f"Experiment '{experiment_id}' not found.")

    solvers = exp.get("solvers_evaluated", [])
    rows = [
        {
            "experiment_id": exp.get("experiment_id"),
            "problem_name": exp.get("problem_name"),
            "experiment_type": exp.get("experiment_type"),
            "solver": s,
            "best_solver": exp.get("best_solver"),
            "best_objective": exp.get("best_objective"),
            "is_feasible": exp.get("is_feasible"),
            "reproducibility_hash": exp.get("reproducibility_hash"),
            "created_at": exp.get("created_at"),
        }
        for s in solvers
    ]
    return create_csv_response(rows=rows, filename=f"experiment_{experiment_id}_solvers.csv")


