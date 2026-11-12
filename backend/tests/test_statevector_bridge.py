"""
Test suite for QX-07.3.2: Statevector Bridge between Quantum Research Lab & Execution Studio.
Validates circuit transfer, gate order preservation, compatibility validation,
execution in Studio, noise comparison, and persistence.
"""

import math
import pytest
from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_bridge_send_to_studio_validation_success(client):
    """Verifies that a compatible research circuit is validated and prepared for studio execution."""
    payload = {
        "num_qubits": 3,
        "num_clbits": 3,
        "operations": [
            {"gate": "H", "targets": [0]},
            {"gate": "CX", "targets": [1], "controls": [0]},
            {"gate": "RX", "targets": [2], "params": [1.5708]},
            {"gate": "MEASURE", "targets": [0], "clbit": 0},
            {"gate": "MEASURE", "targets": [1], "clbit": 1},
            {"gate": "MEASURE", "targets": [2], "clbit": 2},
        ],
        "qaoa_depth_p": 2,
    }

    res = client.post("/api/quantum-research/bridge/send-to-studio", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "READY_FOR_STUDIO"
    assert "Successfully verified and bridged" in data["message"]

    studio_params = data["studio_params"]
    assert studio_params["problem_type"] == "circuit_experiment"
    assert studio_params["algorithm"] == "CIRCUIT"
    assert studio_params["num_qubits"] == 3
    assert len(studio_params["custom_circuit_ops"]) == 6
    assert studio_params["circuit_depth"] > 0
    assert "OPENQASM" in studio_params["qasm2"]


def test_bridge_incompatible_circuit_rejection(client):
    """Verifies that out-of-bounds qubit indices are rejected with HTTP 422."""
    payload = {
        "num_qubits": 2,
        "operations": [
            {"gate": "H", "targets": [0]},
            {"gate": "CX", "targets": [5], "controls": [0]},  # Qubit 5 is out of bounds for 2 qubits!
        ],
    }

    res = client.post("/api/quantum-research/bridge/send-to-studio", json=payload)
    assert res.status_code == 422
    assert "out of bounds" in res.text.lower() or "incompatible" in res.text.lower()


def test_studio_executes_bridged_circuit(client):
    """
    Verifies that Quantum Execution Studio directly ingests and executes the bridged circuit
    on Qiskit Aer, extracting genuine statevector, density matrix, and measurement counts.
    """
    bridged_ops = [
        {"gate": "H", "targets": [0]},
        {"gate": "CX", "targets": [1], "controls": [0]},
        {"gate": "RY", "targets": [1], "params": [0.785398]},
    ]

    exec_req = {
        "problem_type": "circuit_experiment",
        "algorithm": "CIRCUIT",
        "custom_circuit_ops": bridged_ops,
        "num_qubits": 2,
        "num_clbits": 2,
        "shots": 2048,
        "seed": 42,
        "enable_noise_comparison": True,
        "noise_config": {
            "noise_type": "depolarizing",
            "error_probability": 0.05,
            "readout_error_rate": 0.02,
        },
    }

    res = client.post("/api/quantum-execution/run", json=exec_req)
    assert res.status_code == 200, res.text
    data = res.json()

    # 1. Verification of Execution Stages
    stages = data["execution_monitor"]["stages"]
    stage_names = [s["name"] for s in stages]
    assert "Research Lab Circuit Ingestion" in stage_names
    assert "Transpilation & Hardware Basis Mapping" in stage_names
    assert "Quantum State & Density Matrix Analysis" in stage_names
    assert "High-Shot Quantum Measurement Sampling" in stage_names

    # 2. Statevector and Density Matrix Validation
    state_explorer = data["state_explorer"]
    assert state_explorer["is_statevector_computed"] is True
    assert state_explorer["qubit_count"] == 2
    assert state_explorer["total_dimension"] == 4
    amplitudes = state_explorer["amplitudes"]
    assert len(amplitudes) == 4
    total_prob = sum(a["probability"] for a in amplitudes)
    assert math.isclose(total_prob, 1.0, abs_tol=1e-4)

    # 3. Measurement Analysis Validation
    meas = data["measurement_explorer"]
    assert meas["total_shots"] == 2048
    assert len(meas["distribution"]) > 0
    assert sum(meas["raw_counts"].values()) == 2048

    # 4. Hardware Noise Laboratory Validation
    assert data["noise_laboratory"] is not None
    noise_lab = data["noise_laboratory"]
    assert "depolarizing" in noise_lab["noise_model_description"].lower()
    assert 0.0 <= noise_lab["total_variation_distance"] <= 1.0
    assert 0.0 <= noise_lab["quantum_fidelity"] <= 1.0

    # 5. Experiment Persistence & Reproducibility
    assert data["execution_id"].startswith("qx-")
    assert len(data["reproducibility_hash"]) == 64  # SHA-256 hash


def test_empty_custom_circuit_rejected_by_studio(client):
    """Verifies that empty circuit operations payload returns 422 error."""
    exec_req = {
        "problem_type": "circuit_experiment",
        "algorithm": "CIRCUIT",
        "custom_circuit_ops": [],
        "num_qubits": 2,
    }

    res = client.post("/api/quantum-execution/run", json=exec_req)
    assert res.status_code == 422
    assert "requires 'custom_circuit_ops'" in res.text

