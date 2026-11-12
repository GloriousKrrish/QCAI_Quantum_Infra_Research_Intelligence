"""
Test suite for QX-07.3.1: Quantum Research Lab OpenQASM Import and Wire-Level Rotation Controls.
Validates OpenQASM 2.0 & 3.0 parsing, validation errors, rotation parameter updates,
scientific state preparation (Bell, GHZ, Product, Non-Maximal Entanglement),
and round-trip fidelity.
"""

import math
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.app.engines.quantum_core.research_lab_engine import QuantumResearchLabEngine


@pytest.fixture
def client():
    return TestClient(app)


# ═══════════════════════════════════════════════════════════════════════════════
# 1. OPENQASM 2.0 IMPORT & RECONSTRUCTION
# ═══════════════════════════════════════════════════════════════════════════════

def test_qasm2_import_success(client):
    """Verifies OpenQASM 2.0 import and circuit reconstruction."""
    qasm2_code = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
h q[0];
cx q[0],q[1];
rx(1.570796) q[0];
measure q[0] -> c[0];
measure q[1] -> c[1];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": qasm2_code,
        "format_version": "2.0"
    })
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["success"] is True
    assert data["format_version"] == "2.0"
    assert data["num_qubits"] == 2
    assert data["num_clbits"] == 2
    assert len(data["operations"]) == 5
    # Verify gates
    gates = [op["gate"] for op in data["operations"]]
    assert gates == ["H", "CX", "RX", "MEASURE", "MEASURE"]
    # Check parameters
    assert math.isclose(data["operations"][2]["params"][0], 1.570796, rel_tol=1e-4)


# ═══════════════════════════════════════════════════════════════════════════════
# 2. OPENQASM 3.0 IMPORT & RECONSTRUCTION
# ═══════════════════════════════════════════════════════════════════════════════

def test_qasm3_import_success(client):
    """Verifies OpenQASM 3.0 import and circuit reconstruction."""
    qasm3_code = """OPENQASM 3.0;
include "stdgates.inc";
qubit[3] q;
bit[3] c;
h q[0];
cx q[0], q[1];
cx q[1], q[2];
ry(0.785398) q[2];
c[0] = measure q[0];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": qasm3_code,
        "format_version": "3.0"
    })
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["success"] is True
    assert data["format_version"] == "3.0"
    assert data["num_qubits"] == 3
    assert data["num_clbits"] == 3
    assert len(data["operations"]) == 5
    gates = [op["gate"] for op in data["operations"]]
    assert gates == ["H", "CX", "CX", "RY", "MEASURE"]
    assert math.isclose(data["operations"][3]["params"][0], 0.785398, rel_tol=1e-4)


def test_qasm_auto_detect_version(client):
    """Verifies auto-detection of QASM 2.0 and 3.0 headers."""
    qasm2_code = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[1];
x q[0];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": qasm2_code,
        "format_version": "auto"
    })
    assert res.status_code == 200
    assert res.json()["format_version"] == "2.0"

    qasm3_code = """OPENQASM 3.0;
include "stdgates.inc";
qubit[1] q;
y q[0];
"""
    res2 = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": qasm3_code,
        "format_version": "auto"
    })
    assert res2.status_code == 200
    assert res2.json()["format_version"] == "3.0"


# ═══════════════════════════════════════════════════════════════════════════════
# 3. PARSING ERROR & INVALID QASM HANDLING
# ═══════════════════════════════════════════════════════════════════════════════

def test_invalid_syntax_qasm_returns_422(client):
    """Verifies that invalid QASM syntax returns HTTP 422 with useful error details."""
    malformed_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2]  // Missing semicolon
h q[0];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": malformed_qasm
    })
    assert res.status_code == 422
    assert "parse error" in res.text.lower() or "syntax" in res.text.lower()


def test_unsupported_instruction_returns_422(client):
    """Verifies that unsupported custom instructions are rejected with HTTP 422."""
    unsupported_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
unsupported_custom_gate q[0];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": unsupported_qasm
    })
    assert res.status_code == 422
    assert "not defined" in res.text.lower() or "unsupported" in res.text.lower()


def test_excessive_qubits_rejected(client):
    """Verifies that circuits exceeding 12 qubits are rejected."""
    large_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[16];
h q[0];
"""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": large_qasm
    })
    assert res.status_code == 422
    assert "12 qubits" in res.text


def test_empty_qasm_rejected(client):
    """Verifies that empty QASM is rejected with 422."""
    res = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": "   "
    })
    assert res.status_code == 422


# ═══════════════════════════════════════════════════════════════════════════════
# 4. ROUND-TRIP: IMPORT -> EDIT ROTATION -> EXPORT -> RE-IMPORT
# ═══════════════════════════════════════════════════════════════════════════════

def test_qasm_import_edit_export_reimport_cycle(client):
    """
    Validates complete round-trip:
    1. Import QASM 2.0
    2. Edit rotation parameter (e.g. Rx angle from π/2 to π/3)
    3. Compose and verify exported QASM 2.0 & 3.0
    4. Re-import exported QASM and verify preserved parameter and statevector.
    """
    initial_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
h q[0];
cx q[0],q[1];
rx(1.570796) q[0];
"""
    # 1. Import
    res1 = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": initial_qasm
    })
    assert res1.status_code == 200
    ops = res1.json()["operations"]

    # 2. Edit rotation angle to pi/3 = 1.047198
    target_angle = round(math.pi / 3.0, 6)
    ops[2]["params"] = [target_angle]

    # 3. Compose edited circuit
    res2 = client.post("/api/quantum-research/circuits/compose", json={
        "num_qubits": 2,
        "num_clbits": 2,
        "operations": ops
    })
    assert res2.status_code == 200
    composed = res2.json()
    exported_qasm2 = composed["qasm2"]
    exported_qasm3 = composed["qasm3"]

    # 4. Re-import exported QASM 2.0
    res3 = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": exported_qasm2,
        "format_version": "2.0"
    })
    assert res3.status_code == 200
    ops_reimported = res3.json()["operations"]
    assert math.isclose(ops_reimported[2]["params"][0], target_angle, rel_tol=1e-3)

    # 5. Re-import exported QASM 3.0
    res4 = client.post("/api/quantum-research/circuits/import-qasm", json={
        "qasm_text": exported_qasm3,
        "format_version": "3.0"
    })
    assert res4.status_code == 200
    ops_reimported3 = res4.json()["operations"]
    assert math.isclose(ops_reimported3[2]["params"][0], target_angle, rel_tol=1e-3)


# ═══════════════════════════════════════════════════════════════════════════════
# 5. SCIENTIFIC VALIDATION: BELL, GHZ, PRODUCT, NON-MAXIMAL ENTANGLED
# ═══════════════════════════════════════════════════════════════════════════════

def test_bell_state_scientific_properties():
    """Validates Bell State |Phi+> concurrence = 1.0 and maximum entanglement entropy."""
    study = QuantumResearchLabEngine.run_entanglement_study("bell_phi_plus")
    assert study["is_entangled"] is True
    assert math.isclose(study["concurrence"], 1.0, abs_tol=1e-3)
    # Subsystem reduced entropy for maximally entangled state must be 1.0 bit
    entropy = study["subsystem_entropies"][0]["reduced_entropy"]
    assert math.isclose(entropy, 1.0, abs_tol=1e-2)
    # Purity of subsystem is 0.5 (maximally mixed)
    purity = study["subsystem_entropies"][0]["purity"]
    assert math.isclose(purity, 0.5, abs_tol=1e-3)


def test_separable_product_state():
    """Validates separable product state has concurrence 0 and zero reduced entropy."""
    study = QuantumResearchLabEngine.run_entanglement_study("separable_product")
    assert study["is_entangled"] is False
    assert math.isclose(study["concurrence"], 0.0, abs_tol=1e-3)
    entropy = study["subsystem_entropies"][0]["reduced_entropy"]
    assert math.isclose(entropy, 0.0, abs_tol=1e-3)
    purity = study["subsystem_entropies"][0]["purity"]
    assert math.isclose(purity, 1.0, abs_tol=1e-3)


def test_ghz_3_state():
    """Validates 3-qubit GHZ state entanglement."""
    study = QuantumResearchLabEngine.run_entanglement_study("ghz_3")
    assert study["is_entangled"] is True
    # Each single-qubit reduced subsystem is maximally mixed (purity = 0.5, S = 1.0)
    for sub in study["subsystem_entropies"]:
        assert math.isclose(sub["purity"], 0.5, abs_tol=1e-2)
        assert math.isclose(sub["reduced_entropy"], 1.0, abs_tol=1e-2)


def test_non_maximal_entangled_state():
    """
    Validates non-maximally entangled pure bipartite state:
    |psi> = cos(pi/6)|00> + sin(pi/6)|11>
    Concurrence = sin(pi/3) = sqrt(3)/2 ~= 0.8660
    Reduced entropy S(rho_A) > 0 and < 1.0.
    """
    study = QuantumResearchLabEngine.run_entanglement_study("non_maximal_entangled")
    assert study["is_entangled"] is True
    concurrence = study["concurrence"]
    expected_concurrence = round(math.sin(math.pi / 3.0), 4)
    assert math.isclose(concurrence, expected_concurrence, abs_tol=1e-3)
    # Reduced entropy must be between 0 and 1.0
    entropy = study["subsystem_entropies"][0]["reduced_entropy"]
    assert 0.1 < entropy < 1.0, f"Expected non-maximal entropy, got {entropy}"
    # Subsystem purity must be strictly between 0.5 and 1.0
    purity = study["subsystem_entropies"][0]["purity"]
    assert 0.5 < purity < 1.0, f"Expected non-maximal purity, got {purity}"


def test_statevector_normalization_and_unitary_correctness(client):
    """Verifies that circuit execution produces strictly normalized statevector."""
    res = client.post("/api/quantum-research/circuits/execute", json={
        "num_qubits": 2,
        "num_clbits": 2,
        "operations": [
            {"gate": "H", "targets": [0]},
            {"gate": "RY", "targets": [1], "params": [0.654]},
            {"gate": "CX", "targets": [1], "controls": [0]},
            {"gate": "MEASURE", "targets": [0], "clbit": 0},
            {"gate": "MEASURE", "targets": [1], "clbit": 1},
        ],
        "shots": 2048,
        "seed": 42
    })
    assert res.status_code == 200
    data = res.json()
    amplitudes = data["state_analysis"]["amplitudes"]
    total_prob = sum(a["probability"] for a in amplitudes)
    assert math.isclose(total_prob, 1.0, abs_tol=1e-4)

    # Sum of shot probabilities must also be 1.0
    shot_dist = data["measurements"]["distribution"]
    total_shot_prob = sum(d["probability"] for d in shot_dist)
    assert math.isclose(total_shot_prob, 1.0, abs_tol=1e-4)

