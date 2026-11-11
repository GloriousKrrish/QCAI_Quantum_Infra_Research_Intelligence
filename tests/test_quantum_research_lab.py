"""
Automated Integration and Scientific Test Suite for QX-03 Quantum Research Laboratory.
Validates:
- Gate catalog integrity and unitary matrices
- Single gate transformations & Bloch vector updates
- Circuit composition, Aer execution, and step-by-step statevector evolution
- Quantum state preparations (Basis, Bloch, Bell, GHZ, W-State, Custom)
- Superposition explorer (theoretical 1/2^n vs sampled collapse & TVD)
- Entanglement laboratory (entanglement entropy S(rho_A) > 0 vs separable S = 0)
- Measurement laboratory (Z, X, Y bases)
- 8 Landmark Quantum Algorithms (Deutsch-Jozsa, Bernstein-Vazirani, Grover, Teleportation, Superdense, QFT, QPE, VQE)
- Research experiment notebook disk persistence & SHA-256 fingerprint verification
"""

import math
import numpy as np
import pytest

from backend.app.engines.quantum_core.research_lab_engine import (
    RESEARCH_GATE_CATALOG,
    QuantumResearchLabEngine,
)


def test_gate_catalog_integrity():
    assert len(RESEARCH_GATE_CATALOG) >= 16
    for gate_id, info in RESEARCH_GATE_CATALOG.items():
        assert "name" in info
        assert "matrix" in info
        matrix = info["matrix"]
        if gate_id in ["CX", "CZ", "SWAP", "CP"]:
            assert len(matrix) == 4
            assert len(matrix[0]) == 4
        elif gate_id not in ["BARRIER", "MEASURE", "CCX", "CSWAP"]:
            assert len(matrix) == 2
            assert len(matrix[0]) == 2


def test_single_gate_hadamard_evolution():
    res = QuantumResearchLabEngine.apply_single_gate_experiment("H", 0.0)
    assert res["gate"]["id"] == "H"
    initial_bloch = res["before_state"]["reduced_states"][0]["bloch_vector"]
    final_bloch = res["after_state"]["reduced_states"][0]["bloch_vector"]
    assert abs(initial_bloch["z"] - 1.0) < 1e-4  # Z = 1 (|0>)
    assert abs(final_bloch["x"] - 1.0) < 1e-4  # X = 1 (|+>)
    assert abs(final_bloch["z"]) < 1e-4  # Z = 0


def test_single_gate_pauli_x():
    res = QuantumResearchLabEngine.apply_single_gate_experiment("X", 0.0)
    final_bloch = res["after_state"]["reduced_states"][0]["bloch_vector"]
    assert abs(final_bloch["z"] - (-1.0)) < 1e-4  # X|0> = |1>, Z = -1


def test_circuit_composer_ghz_state():
    ops = [
        {"gate": "H", "targets": [0]},
        {"gate": "CX", "targets": [1], "controls": [0]},
        {"gate": "CX", "targets": [2], "controls": [1]},
    ]
    qc = QuantumResearchLabEngine.build_circuit_from_ops(3, 3, ops)
    decon = QuantumResearchLabEngine.deconstruct_circuit(qc)
    assert decon["num_qubits"] == 3
    assert decon["total_gates"] == 3
    assert "OPENQASM" in decon["qasm2"] or "include" in decon["qasm2"]

    analysis = QuantumResearchLabEngine.compute_state_analysis(qc)
    assert analysis["is_statevector_computed"] is True
    amps = {a["bitstring"]: a["probability"] for a in analysis["amplitudes"]}
    assert abs(amps["000"] - 0.5) < 1e-4
    assert abs(amps["111"] - 0.5) < 1e-4
    assert abs(amps.get("001", 0.0)) < 1e-4


def test_step_by_step_simulation():
    ops = [
        {"gate": "H", "targets": [0]},
        {"gate": "CX", "targets": [1], "controls": [0]},
    ]
    steps = QuantumResearchLabEngine.simulate_step_by_step(2, ops)
    assert len(steps) == 3  # Initial + H + CX
    step0_amps = {a["bitstring"]: a["probability"] for a in steps[0]["state_analysis"]["amplitudes"]}
    step1_amps = {a["bitstring"]: a["probability"] for a in steps[1]["state_analysis"]["amplitudes"]}
    step2_amps = {a["bitstring"]: a["probability"] for a in steps[2]["state_analysis"]["amplitudes"]}

    assert abs(step0_amps["00"] - 1.0) < 1e-4
    assert abs(step1_amps["00"] - 0.5) < 1e-4
    assert abs(step1_amps["01"] - 0.5) < 1e-4
    assert abs(step2_amps["00"] - 0.5) < 1e-4
    assert abs(step2_amps["11"] - 0.5) < 1e-4


def test_state_preparation_bell_and_w():
    # Bell |Phi+>
    bell = QuantumResearchLabEngine.prepare_quantum_state("bell_state", {"bell_type": "phi_plus"})
    amps = {a["bitstring"]: a["probability"] for a in bell["state_analysis"]["amplitudes"]}
    assert abs(amps["00"] - 0.5) < 1e-4
    assert abs(amps["11"] - 0.5) < 1e-4

    # W-State (3 qubits)
    w_res = QuantumResearchLabEngine.prepare_quantum_state("w_state", {"qubit_count": 3})
    w_amps = {a["bitstring"]: a["probability"] for a in w_res["state_analysis"]["amplitudes"]}
    assert abs(w_amps["001"] - 1/3) < 1e-3
    assert abs(w_amps["010"] - 1/3) < 1e-3
    assert abs(w_amps["100"] - 1/3) < 1e-3
    assert abs(w_amps.get("000", 0.0)) < 1e-4


def test_superposition_explorer():
    res = QuantumResearchLabEngine.run_superposition_study(qubit_count=3, shots=2000)
    assert res["qubit_count"] == 3
    assert res["total_states"] == 8
    assert abs(res["theoretical_probability_per_state"] - 0.125) < 1e-4
    assert res["total_variation_distance"] < 0.15
    total_counts = sum(item["counts"] for item in res["comparison"])
    assert total_counts == 2000


def test_entanglement_partial_trace_entropy():
    # Entangled Bell state
    bell_ent = QuantumResearchLabEngine.run_entanglement_study("bell_phi_plus")
    assert bell_ent["is_entangled"] is True
    assert bell_ent["subsystem_entropies"][0]["reduced_entropy"] > 0.6  # ln(2) / log2 ~ 1.0

    # Separable state
    sep = QuantumResearchLabEngine.run_entanglement_study("separable_product")
    assert sep["is_entangled"] is False
    assert sep["subsystem_entropies"][0]["reduced_entropy"] < 1e-4


def test_measurement_bases():
    # In |+> state, Z-basis is 50/50, but X-basis should collapse to 100% |0>
    z_res = QuantumResearchLabEngine.run_measurement_basis_study("plus_state", "Z", shots=1000)
    assert 400 < z_res["measurement_results"]["raw_counts"].get("0", 0) < 600

    x_res = QuantumResearchLabEngine.run_measurement_basis_study("plus_state", "X", shots=1000)
    assert x_res["measurement_results"]["raw_counts"].get("0", 0) == 1000  # |+> in X basis is eigenstate |0>_x


def test_algorithms_deutsch_jozsa():
    dj_const = QuantumResearchLabEngine.execute_quantum_algorithm("deutsch_jozsa", {"oracle_type": "constant_zero", "num_qubits": 3})
    assert dj_const["classification_result"] == "CONSTANT"

    dj_bal = QuantumResearchLabEngine.execute_quantum_algorithm("deutsch_jozsa", {"oracle_type": "balanced", "num_qubits": 3})
    assert dj_bal["classification_result"] == "BALANCED"


def test_algorithms_bernstein_vazirani():
    hidden = "101"
    bv = QuantumResearchLabEngine.execute_quantum_algorithm("bernstein_vazirani", {"secret_string": hidden})
    assert bv["recovered_string"] == hidden
    assert bv["success"] is True


def test_algorithms_grovers_search():
    target = "10"
    grover = QuantumResearchLabEngine.execute_quantum_algorithm("grover", {"num_qubits": 2, "marked_state": target})
    assert grover["marked_state"] == target
    assert grover["measurement_results"]["most_frequent_bitstring"] == target
    # With 2048 shots, 10 should dominate with > 90% (>= 1843 counts)
    assert grover["measurement_results"]["raw_counts"][target] > 1800


def test_algorithms_quantum_teleportation():
    tel = QuantumResearchLabEngine.execute_quantum_algorithm("teleportation", {"theta": 1.25, "phi": 0.78})
    assert "takeaway" in tel
    assert "circuit" in tel


def test_algorithms_superdense_coding():
    for msg in ["00", "01", "10", "11"]:
        sd = QuantumResearchLabEngine.execute_quantum_algorithm("superdense_coding", {"classical_bits": msg})
        assert sd["decoded_bits"] == msg
        assert sd["success"] is True


def test_algorithms_qft_and_qpe():
    qft = QuantumResearchLabEngine.execute_quantum_algorithm("qft", {"num_qubits": 3})
    assert "circuit" in qft

    qpe = QuantumResearchLabEngine.execute_quantum_algorithm("qpe", {"phase": 0.25})
    assert abs(qpe["exact_phase"] - 0.25) < 1e-4


def test_algorithms_vqe():
    vqe = QuantumResearchLabEngine.execute_quantum_algorithm("vqe", {"ansatz_theta": 0.7854})
    assert "energy_expectation" in vqe
    assert "<Z0 Z1>" in vqe["energy_components"]


def test_research_notebook_persistence():
    saved = QuantumResearchLabEngine.save_research_experiment(
        title="Automated Unit Test Bell State Verification",
        hypothesis="Validation of Phi+ state formation and concurrence",
        experiment_type="entanglement",
        circuit_ops=[
            {"gate": "H", "targets": [0]},
            {"gate": "CX", "targets": [1], "controls": [0]},
        ],
        num_qubits=2,
        results_data={"reduced_entropy": 0.6931, "fidelity": 1.0},
        observations="Perfect fidelity observed under ideal statevector simulation.",
    )
    assert saved["experiment_id"] is not None
    assert "reproducibility_hash" in saved
    assert len(saved["reproducibility_hash"]) == 64

    # Load back
    loaded = QuantumResearchLabEngine.get_research_experiment(saved["experiment_id"])
    assert loaded is not None
    assert loaded["title"] == "Automated Unit Test Bell State Verification"
    assert loaded["reproducibility_hash"] == saved["reproducibility_hash"]
