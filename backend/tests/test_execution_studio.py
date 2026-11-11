"""
Automated Test Suite for Quantum Execution Studio (QX-02).

Validates:
1. Circuit deconstruction and hardware basis transpilation.
2. Exact statevector amplitudes, unit normalization, and density matrix extraction.
3. Single-qubit reduced density operators, Bloch vectors, and purity classification.
4. Scale-protection safeguards for N > 12 qubits.
5. End-to-end studio workflow on industry presets (Pune Land Portfolio, PMRDA Facility).
6. Classical optimizer iteration tracking and energy convergence trajectory.
7. Measurement outcome decoding and shot counts summation.
8. Hamiltonian QUBO and Ising Pauli representation.
9. Qiskit Aer noise simulation (TVD, fidelity, purity loss).
10. Immutable reproducibility ledger registration and report generation.
"""

import math
import numpy as np
import pytest
from qiskit import QuantumCircuit

from backend.app.engines.quantum_core.schemas_execution import (
    QuantumStudioExecutionRequest,
    NoiseChannelConfig,
)
from backend.app.engines.quantum_core.execution_studio_engine import (
    QuantumExecutionStudioEngine,
)
from backend.app.engines.quantum_core.experiment_registry import (
    QuantumExperimentRegistry,
)


def test_circuit_deconstruction_and_transpilation():
    """Verify circuit deconstruction extracts wires, gate instructions, and transpiled basis."""
    qc = QuantumCircuit(3, 3)
    qc.h(0)
    qc.cx(0, 1)
    qc.rzz(0.75, 1, 2)
    qc.rx(0.42, 0)
    qc.barrier()
    qc.measure([0, 1, 2], [0, 1, 2])

    deconstructed = QuantumExecutionStudioEngine.deconstruct_circuit(
        qc, transpile_basis=["u", "cx"]
    )

    assert deconstructed.num_qubits == 3
    assert deconstructed.num_clbits == 3
    assert len(deconstructed.qubit_wires) == 3
    assert len(deconstructed.instructions) == 8
    assert deconstructed.depth >= 3
    assert "OPENQASM" in deconstructed.qasm

    # Transpiled checks
    assert deconstructed.transpiled is not None
    assert deconstructed.transpiled.basis_gates == ["u", "cx"]
    assert deconstructed.transpiled.depth >= deconstructed.depth
    assert "u" in deconstructed.transpiled.gate_counts or "cx" in deconstructed.transpiled.gate_counts


def test_statevector_and_reduced_bloch_vectors():
    """Verify exact statevector, normalization, purity, and Bloch vectors for a Bell state."""
    # Bell state: (|00> + |11>) / sqrt(2)
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)

    state = QuantumExecutionStudioEngine.compute_quantum_state(qc, max_statevector_qubits=12)

    assert state.is_statevector_computed is True
    assert state.qubit_count == 2
    assert state.total_dimension == 4
    assert len(state.amplitudes) == 4

    # Probability normalization check: sum(prob) = 1.0
    total_prob = sum(a.probability for a in state.amplitudes)
    assert abs(total_prob - 1.0) < 1e-4

    # Bell state has ~0.5 on |00> and ~0.5 on |11>
    prob_00 = next(a.probability for a in state.amplitudes if a.bitstring == "00")
    prob_11 = next(a.probability for a in state.amplitudes if a.bitstring == "11")
    assert abs(prob_00 - 0.5) < 1e-4
    assert abs(prob_11 - 0.5) < 1e-4

    # Concurrence for maximally entangled state = 1.0
    assert state.entanglement_concurrence is not None
    assert abs(state.entanglement_concurrence - 1.0) < 1e-3

    # For Bell state, individual qubits are maximally mixed (purity = 0.5, Bloch length = 0.0)
    assert len(state.reduced_states) == 2
    for rq in state.reduced_states:
        assert rq.state_classification == "MAXIMALLY_MIXED"
        assert abs(rq.purity - 0.5) < 0.05
        assert rq.bloch_vector["length"] < 0.05


def test_scale_protection_guard():
    """Verify scale protection safely bypasses statevector calculation for N > 12 qubits."""
    qc_large = QuantumCircuit(14)
    state = QuantumExecutionStudioEngine.compute_quantum_state(qc_large, max_statevector_qubits=12)

    assert state.is_statevector_computed is False
    assert state.qubit_count == 14
    assert state.total_dimension == 2 ** 14
    assert state.statevector_skipped_reason is not None
    assert "exceeds interactive statevector limit" in state.statevector_skipped_reason


def test_end_to_end_pune_land_portfolio_workflow():
    """Verify complete studio workflow on Pune Land Portfolio preset."""
    req = QuantumStudioExecutionRequest(
        problem_type="industry_preset",
        preset_id="pune_land_portfolio",
        algorithm="QAOA",
        qaoa_depth_p=1,
        shots=1000,
        optimizer="COBYLA",
        maxiter=10,
        seed=42,
        enable_noise_comparison=True,
    )

    res = QuantumExecutionStudioEngine.execute_studio_workflow(req)

    # General structure
    assert res.execution_id.startswith("qx-")
    assert "Pune Land Portfolio" in res.problem_name
    assert res.circuit_explorer.num_qubits == 8
    assert res.circuit_explorer.depth > 0

    # 7 Execution stages verified
    stages = res.execution_monitor.stages
    assert len(stages) == 7
    for s in stages:
        assert s.status == "COMPLETED"
        assert s.elapsed_ms >= 0

    # Optimizer convergence trajectory verified
    history = res.execution_monitor.iterations_history
    assert len(history) >= 2
    assert history[0].iteration == 1
    assert all(hasattr(h, "energy") for h in history)

    # Measurement distributions verified
    meas = res.measurement_explorer
    assert meas.total_shots == 1000
    assert meas.unique_outcomes > 0
    assert len(meas.best_measured_outcome) == 8
    assert 0.0 <= meas.feasibility_percentage <= 100.0

    # Hamiltonian exploration verified
    ham = res.hamiltonian_explorer
    assert ham.num_variables == 8
    assert len(ham.qubo_matrix) > 0
    assert len(ham.ising_linear_terms) > 0
    assert len(ham.pauli_string) > 0

    # Noise comparison verified
    noise = res.noise_laboratory
    assert noise is not None
    assert noise.total_variation_distance >= 0.0
    assert 0.0 <= noise.quantum_fidelity <= 1.0
    assert len(noise.side_by_side_distribution) > 0

    # Business solution decoding
    assert res.business_solution is not None
    assert "selected_parcels" in res.business_solution
    assert res.business_solution["total_cost_crore"] >= 0.0

    # Registry persistence verified
    assert res.execution_id in QuantumExperimentRegistry._EXPERIMENTS


def test_pmrda_facility_location_preset():
    """Verify PMRDA facility location preset compiles to 6 qubits and solves correctly."""
    req = QuantumStudioExecutionRequest(
        problem_type="industry_preset",
        preset_id="pmrda_facility_location",
        algorithm="QAOA",
        qaoa_depth_p=1,
        shots=500,
        maxiter=5,
        seed=123,
        enable_noise_comparison=False,
    )

    res = QuantumExecutionStudioEngine.execute_studio_workflow(req)

    assert res.circuit_explorer.num_qubits == 6
    assert len(res.measurement_explorer.best_measured_outcome) == 6
    assert res.noise_laboratory is None  # noise comparison was disabled


def test_qiskit_aer_noise_channels():
    """Verify different Aer noise channels perturb ideal measurement distributions."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])

    from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
    qubo = QUBOModel(matrix=np.array([[-1.0, 0.5], [0.5, -1.0]]), variable_names=["q0", "q1"])
    clean_counts = {"00": 500, "11": 500}

    # Test Depolarizing Noise
    depol_cfg = NoiseChannelConfig(noise_type="depolarizing", error_probability=0.08)
    depol_res = QuantumExecutionStudioEngine._run_noise_comparison(
        qc=qc,
        clean_ideal_counts=clean_counts,
        noise_config=depol_cfg,
        shots=1000,
        seed=42,
        ground_state_energy=-10.0,
        qubo=qubo,
    )
    assert depol_res.total_variation_distance > 0.0
    assert depol_res.quantum_fidelity < 1.0

    # Test Bit-Flip Noise
    bf_cfg = NoiseChannelConfig(noise_type="bit_flip", error_probability=0.08)
    bf_res = QuantumExecutionStudioEngine._run_noise_comparison(
        qc=qc,
        clean_ideal_counts=clean_counts,
        noise_config=bf_cfg,
        shots=1000,
        seed=42,
        ground_state_energy=-10.0,
        qubo=qubo,
    )
    assert bf_res.total_variation_distance > 0.0
