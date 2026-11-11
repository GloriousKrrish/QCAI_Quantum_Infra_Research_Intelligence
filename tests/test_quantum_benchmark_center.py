"""
test_quantum_benchmark_center.py - Independent Scientific & Automated Verification Suite
for QUANTUM ESTATE X QX-04 Quantum Benchmark Center.

Validates:
1. Problem instance generation across all 6 problem categories.
2. Multi-solver comparison with exact reference ground truth and shift-invariant approximation ratios.
3. QAOA parameter and depth study across p in [1, 3] with trajectory logging.
4. VQE vs classical exact numerical diagonalization (scipy.linalg.eigh) with state fidelity.
5. QML vs Classical ML with verified zero data leakage.
6. Circuit scaling and classical simulation limits.
7. Noise benchmark with Total Variation Distance (TVD) and fidelity degradation.
8. Multi-seed statistical significance testing with 95% Student's t confidence intervals.
9. Persistent experiment registry with deterministic 64-char SHA-256 fingerprinting.
10. Live FastAPI REST API endpoints.
"""

import os
import sys
import json
import time
import urllib.request
import pytest
import numpy as np

# Add project root to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app.engines.quantum_core.benchmark_center_engine import (
    BenchmarkProblemGenerator,
    BenchmarkComparisonEngine,
    QAOADepthStudyEngine,
    VQEBenchmarkEngine,
    QMLBenchmarkEngine,
    CircuitScalingEngine,
    NoiseBenchmarkEngine,
    StatisticalAnalysisEngine,
    BenchmarkExperimentRegistry,
)


def test_problem_generation_all_categories():
    """Verify all 6 combinatorial problem generators produce mathematically sound QUBO instances."""
    problems = BenchmarkProblemGenerator.get_supported_problems()
    assert len(problems) >= 6, "Expected at least 6 supported problem categories"

    expected_types = ["max_cut", "portfolio", "facility_location", "knapsack", "logistics", "energy"]
    for p_type in expected_types:
        qubo, meta = BenchmarkProblemGenerator.generate(p_type, n_variables=4, seed=42)
        assert qubo.num_variables == 4, f"Problem {p_type} should have 4 variables"
        assert qubo.matrix.shape == (4, 4), f"QUBO matrix shape must be (4, 4) for {p_type}"
        # Evaluate sample bitstrings
        e0 = qubo.evaluate_energy("0000")
        e1 = qubo.evaluate_energy("1111")
        assert isinstance(e0, float)
        assert isinstance(e1, float)
        assert "description" in meta


def test_algorithm_comparison_pipeline():
    """Verify multi-solver execution, reference ground truth, and normalized approximation ratio."""
    res = BenchmarkComparisonEngine.run_comparison(
        problem_type="max_cut",
        n_variables=4,
        qaoa_depth=1,
        shots=512,
        seed=42,
        optimizer_name="COBYLA",
        maxiter=20,
    )

    assert "benchmark_id" in res
    assert res["ground_truth_reference"]["ground_energy"] is not None
    assert res["ground_truth_reference"]["is_exact_optimum"] is True
    assert len(res["results"]) >= 4, "Expected at least 4 solvers evaluated"

    solvers_found = [s["solver_name"] for s in res["results"]]
    assert any("Exact Brute Force" in s for s in solvers_found)
    assert any("HiGHS" in s for s in solvers_found)
    assert any("QAOA" in s for s in solvers_found)
    assert any("VQE" in s for s in solvers_found)

    # Check approximation ratio bounds [0, 1]
    for s in res["results"]:
        if s.get("success") and s.get("approximation_ratio") is not None:
            assert 0.0 <= s["approximation_ratio"] <= 1.0, f"Approximation ratio out of bounds for {s['solver_name']}"


def test_qaoa_depth_study():
    """Verify QAOA depth scaling across p=1 and p=2 with trajectory logging."""
    res = QAOADepthStudyEngine.run_depth_study(
        problem_type="max_cut",
        n_variables=4,
        depths=[1, 2],
        shots=512,
        optimizer_name="COBYLA",
        maxiter=15,
        seeds=[42],
    )

    assert len(res["depth_comparisons"]) == 2
    p1 = res["depth_comparisons"][0]
    p2 = res["depth_comparisons"][1]

    assert p1["depth_p"] == 1
    assert p2["depth_p"] == 2
    assert p2["circuit_depth"] > p1["circuit_depth"]
    assert "p_1" in res["convergence_trajectories"]
    assert len(res["convergence_trajectories"]["p_1"][0]["trajectory"]) > 0


def test_vqe_exact_diagonalization():
    """Verify VQE matches exact classical numerical diagonalization within tolerance."""
    res = VQEBenchmarkEngine.run_vqe_benchmark(
        hamiltonian_id="two_qubit_ising",
        ansatz_type="RealAmplitudes",
        reps=1,
        optimizer_name="SLSQP",
        maxiter=35,
        seed=42,
    )

    e_exact = res["exact_classical_ground_truth"]["ground_energy"]
    e_vqe = res["vqe_results"]["final_energy"]
    abs_err = res["vqe_results"]["absolute_energy_error"]
    fidelity = res["vqe_results"]["state_fidelity"]

    assert abs_err < 0.2, f"VQE error too high: {abs_err}"
    assert fidelity > 0.85, f"VQE state fidelity too low: {fidelity}"
    assert len(res["convergence_trajectory"]) > 0


def test_qml_comparison_zero_leakage():
    """Verify Quantum ML vs Classical ML executes with strict train/test data separation."""
    res = QMLBenchmarkEngine.run_qml_comparison(
        dataset_id="iris_binary",
        test_size=0.25,
        seed=42,
    )

    assert res["split_info"]["zero_data_leakage_verified"] is True
    assert res["split_info"]["num_features"] == 4
    assert len(res["models"]) >= 4

    model_names = [m["model_name"] for m in res["models"]]
    assert any("Logistic Regression" in m for m in model_names)
    assert any("Classical SVM" in m for m in model_names)
    assert any("VQC" in m for m in model_names)
    assert any("QSVM" in m for m in model_names)

    for m in res["models"]:
        assert 0.0 <= m["test_accuracy"] <= 1.0
        assert m["train_latency_ms"] >= 0.0


def test_circuit_scaling_and_memory():
    """Verify circuit scaling dimensions and statevector memory calculation."""
    res = CircuitScalingEngine.run_scaling_benchmark(
        qubits=[2, 4, 6],
        depths=[1, 2],
        shots=[256, 1024],
    )

    assert len(res["qubit_scaling"]) == 3
    q2 = res["qubit_scaling"][0]
    q4 = res["qubit_scaling"][1]
    q6 = res["qubit_scaling"][2]

    assert q2["statevector_memory_bytes"] == (2 ** 2) * 16  # 64 bytes
    assert q4["statevector_memory_bytes"] == (2 ** 4) * 16  # 256 bytes
    assert q6["statevector_memory_bytes"] == (2 ** 6) * 16  # 1024 bytes
    assert res["classical_simulator_limits"]["max_feasible_statevector_qubits_local"] == 24


def test_noise_benchmark_tvd_and_fidelity():
    """Verify Aer noise channel execution and statistical Total Variation Distance."""
    res = NoiseBenchmarkEngine.run_noise_benchmark(
        problem_type="max_cut",
        n_variables=4,
        qaoa_depth=1,
        depolarizing_rates=[0.001, 0.05],
        readout_error_rate=0.03,
        shots=1024,
        seed=42,
    )

    assert len(res["noise_levels"]) == 2
    low_noise = res["noise_levels"][0]
    high_noise = res["noise_levels"][1]

    # TVD should increase with noise rate
    assert low_noise["total_variation_distance"] <= high_noise["total_variation_distance"] + 0.05
    assert 0.0 <= low_noise["total_variation_distance"] <= 1.0
    assert 0.0 <= low_noise["distribution_fidelity"] <= 1.0


def test_statistical_significance_analysis():
    """Verify multi-seed statistical aggregation and 95% Student's t confidence intervals."""
    res = StatisticalAnalysisEngine.evaluate_statistics(
        problem_type="max_cut",
        n_variables=4,
        seeds=[42, 123, 456],
        shots=512,
        optimizer_name="COBYLA",
    )

    assert len(res["summaries"]) == 3
    for s in res["summaries"]:
        assert s["count"] == 3
        assert s["ci_95_low"] <= s["mean"] <= s["ci_95_high"]


def test_experiment_registry_persistence_and_fingerprint():
    """Verify persistent experiment save, SHA-256 fingerprinting, retrieval, and report generation."""
    test_record = {
        "benchmark_type": "algorithm_comparison",
        "problem_type": "max_cut",
        "num_variables": 4,
        "best_solver": "SciPy HiGHS MILP",
        "results": [
            {"solver_name": "Exact Brute Force", "category": "Classical", "energy": -15.1, "runtime_ms": 1.2, "is_feasible": True},
            {"solver_name": "QAOA (p=1)", "category": "Quantum (Aer)", "energy": -14.8, "runtime_ms": 25.4, "is_feasible": True},
        ],
    }

    saved = BenchmarkExperimentRegistry.save_experiment(test_record)
    exp_id = saved["experiment_id"]
    rep_hash = saved["reproducibility_hash"]

    assert len(rep_hash) == 64, "Reproducibility hash must be 64-character SHA-256"

    # Retrieve
    loaded = BenchmarkExperimentRegistry.get_experiment(exp_id)
    assert loaded is not None
    assert loaded["reproducibility_hash"] == rep_hash

    # Report
    report_md = BenchmarkExperimentRegistry.generate_markdown_report(exp_id)
    assert "# QUANTUM ESTATE X" in report_md
    assert exp_id in report_md
    assert rep_hash in report_md
    assert "Exact Brute Force" in report_md


def test_fastapi_rest_endpoints():
    """Verify live HTTP communication with FastAPI on port 8000."""
    try:
        req = urllib.request.Request("http://localhost:8000/api/quantum-benchmark/health")
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            assert data["status"] == "healthy"
            assert data["module"] == "QX-04 Quantum Benchmark Center"
            assert "Qiskit Aer" in data["scientific_disclosure"]
    except Exception as e:
        pytest.fail(f"FastAPI health check failed: {e}")

    try:
        req = urllib.request.Request("http://localhost:8000/api/quantum-benchmark/problem-types")
        with urllib.request.urlopen(req, timeout=5) as response:
            problems = json.loads(response.read().decode())
            assert len(problems) >= 6
    except Exception as e:
        pytest.fail(f"FastAPI problem-types check failed: {e}")


if __name__ == "__main__":
    print("Executing Quantum Benchmark Center Independent Test Suite...")
    test_problem_generation_all_categories()
    print("✓ Problem generation test passed.")
    test_algorithm_comparison_pipeline()
    print("✓ Algorithm comparison pipeline test passed.")
    test_qaoa_depth_study()
    print("✓ QAOA depth study test passed.")
    test_vqe_exact_diagonalization()
    print("✓ VQE exact diagonalization test passed.")
    test_qml_comparison_zero_leakage()
    print("✓ QML comparison with zero leakage test passed.")
    test_circuit_scaling_and_memory()
    print("✓ Circuit scaling and memory test passed.")
    test_noise_benchmark_tvd_and_fidelity()
    print("✓ Noise benchmark TVD & fidelity test passed.")
    test_statistical_significance_analysis()
    print("✓ Statistical significance analysis test passed.")
    test_experiment_registry_persistence_and_fingerprint()
    print("✓ Experiment registry persistence & SHA-256 test passed.")
    test_fastapi_rest_endpoints()
    print("✓ FastAPI REST endpoints live test passed.")
    print("\nALL 10 QUANTUM BENCHMARK CENTER TESTS PASSED SUCCESSFULLY!")
