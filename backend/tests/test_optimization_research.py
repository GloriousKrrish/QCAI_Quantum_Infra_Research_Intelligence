"""
test_optimization_research.py - Comprehensive Scientific Test Suite for Phase 05.7.

Validates all 19 research and scientific benchmarking capabilities:
  1. Controlled problem instance generation & independent validators
  2. QUBO matrix properties, conditioning, and constant offsets
  3. Exact combinatorial baseline solvers (Brute Force, HiGHS MILP)
  4. Heuristic classical solvers (Greedy, Simulated Annealing)
  5. QAOA depth scaling across p in [1, 2]
  6. Variational parameter strategies (linear ramp, random, fourier)
  7. Finite-shot measurement sampling sensitivity & confidence intervals
  8. QUBO penalty parameter sweeps & matrix ill-conditioning
  9. Multi-solver head-to-head comparison with normalized ratios
 10. Solution distribution profiling (best sampled vs expected vs mode vs ground)
 11. Quantum noise channels (depolarizing, bit-flip, readout)
 12. Critical noise threshold detection & robustness classification
 13. Problem size scaling (O(2^N) statevector memory tracking)
 14. Algorithmic circuit resource profiler & gate budgets
 15. Experiment registry & 64-character SHA-256 reproducibility hashes
 16. Publication-grade 19-section optimization research reports
 17. FastAPI GET /api/optimization/research/health
 18. FastAPI POST /run, GET /experiments, GET /reports/{id}
 19. FastAPI specialized scientific endpoints (scaling, depth, shots, penalty, distribution, noise, resources)
"""

from __future__ import annotations
import pytest
import numpy as np
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.optimization.research import (
    OptimizationProblemType,
    OptimizationSolverType,
    QAOAStrategyType,
    OptimizationNoiseType,
    ControlledProblemGenerator,
    ControlledInstance,
    SolverComparisonEngine,
    SolverComparisonConfig,
    QAOADepthAnalyzer,
    QAOADepthConfig,
    ShotCountAnalyzer,
    ShotAnalysisConfig,
    PenaltySensitivityAnalyzer,
    PenaltyAnalysisConfig,
    ApproximationQualityEngine,
    SolutionDistributionConfig,
    OptimizationNoiseAnalyzer,
    OptimizationNoiseConfig,
    ProblemScalingEngine,
    ScalingStudyConfig,
    OptimizationResourceProfiler,
    OptimizationResourceConfig,
    OptimizationExperimentRegistry,
    OptimizationReportGenerator,
    OptimizationResearchReport,
)

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_registry():
    OptimizationExperimentRegistry.clear()
    yield
    OptimizationExperimentRegistry.clear()


# ── Test 1: Controlled Problem Instance Generation ───────────────────────────

def test_controlled_instance_generation():
    for p_type in [
        OptimizationProblemType.PORTFOLIO,
        OptimizationProblemType.KNAPSACK,
        OptimizationProblemType.FACILITY_LOCATION,
        OptimizationProblemType.RESOURCE_ALLOCATION,
    ]:
        inst = ControlledProblemGenerator.generate(
            problem_type=p_type,
            n_variables=6,
            seed=42,
        )
        assert isinstance(inst, ControlledInstance)
        assert inst.qubo.num_variables >= 6
        assert inst.n_variables >= 6
        assert inst.provenance.startswith("SYNTHETIC_")

        # Check independent validators exist and return expected types
        test_bstr = "1" * inst.qubo.num_variables
        obj_val = inst.eval_unpenalized(test_bstr)
        assert isinstance(obj_val, (int, float))

        is_feas, viol, details = inst.check_feasibility(test_bstr)
        assert isinstance(is_feas, bool)
        assert isinstance(viol, (int, float))
        assert isinstance(details, dict)


# ── Test 2: QUBO Matrix Properties & Conditioning ────────────────────────────

def test_qubo_matrix_properties():
    inst = ControlledProblemGenerator.generate(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=6,
        seed=42,
    )
    qubo = inst.qubo
    q_mat = qubo.to_dense_matrix()
    assert q_mat.shape == (6, 6)

    # Offset must be accessible and finite
    assert np.isfinite(qubo.constant_offset)

    # SVD condition number check
    s_vals = np.linalg.svd(0.5 * (q_mat + q_mat.T), compute_uv=False)
    assert len(s_vals) == 6
    assert s_vals[0] >= s_vals[-1] >= 0.0


# ── Test 3: Exact Combinatorial Baseline Solvers Consistency ─────────────────

def test_exact_solvers_consistency():
    inst = ControlledProblemGenerator.generate(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        seed=101,
    )
    qubo = inst.qubo

    from backend.app.engines.optimization.classical.brute_force_solver import BruteForceSolver
    from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver

    bf = BruteForceSolver(max_variables=14)
    bf_sol = bf.solve(qubo)

    milp = HiGHSMILPSolver()
    milp_sol = milp.solve(qubo)

    assert abs(bf_sol.ground_energy - milp_sol.optimal_energy) < 1e-4
    assert qubo.evaluate_energy(bf_sol.ground_bitstring) == pytest.approx(bf_sol.ground_energy, abs=1e-4)
    assert qubo.evaluate_energy(milp_sol.optimal_bitstring) == pytest.approx(milp_sol.optimal_energy, abs=1e-4)


# ── Test 4: Heuristic Classical Solvers Consistency ──────────────────────────

def test_heuristic_solvers_consistency():
    inst = ControlledProblemGenerator.generate(
        problem_type=OptimizationProblemType.KNAPSACK,
        n_variables=6,
        seed=42,
    )
    qubo = inst.qubo

    from backend.app.engines.optimization.classical.greedy_solver import GreedySolver
    from backend.app.engines.optimization.classical.simulated_annealing import SimulatedAnnealingSolver

    gr_sol = GreedySolver().solve(qubo)
    assert len(gr_sol.best_bitstring) == qubo.num_variables
    assert qubo.evaluate_energy(gr_sol.best_bitstring) == pytest.approx(gr_sol.best_energy, abs=1e-4)

    sa_sol = SimulatedAnnealingSolver(n_reads=256, seed=42).solve(qubo)
    assert len(sa_sol.best_bitstring) == qubo.num_variables
    assert qubo.evaluate_energy(sa_sol.best_bitstring) == pytest.approx(sa_sol.best_energy, abs=1e-4)


# ── Test 5: QAOA Depth Scaling ───────────────────────────────────────────────

def test_qaoa_depth_scaling():
    cfg = QAOADepthConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        depth_range=[1, 2],
        strategies=[QAOAStrategyType.LINEAR_RAMP],
        shots=512,
        maxiter=15,
        seed=42,
    )
    res = QAOADepthAnalyzer.analyze_depth(config=cfg)
    assert len(res.points) == 2
    assert res.points[0].depth_p == 1
    assert res.points[1].depth_p == 2
    assert res.points[1].circuit_depth >= res.points[0].circuit_depth
    assert res.optimal_depth_recommendation in [1, 2]
    assert len(res.depth_scaling_analysis) > 10


# ── Test 6: Variational Parameter Strategies ─────────────────────────────────

def test_qaoa_parameter_strategies():
    cfg = QAOADepthConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        depth_range=[1],
        strategies=[QAOAStrategyType.LINEAR_RAMP, QAOAStrategyType.RANDOM, QAOAStrategyType.FOURIER],
        shots=512,
        maxiter=15,
        seed=42,
    )
    res = QAOADepthAnalyzer.analyze_depth(config=cfg)
    assert len(res.points) == 3
    strategies_evaluated = {pt.strategy for pt in res.points}
    assert "linear_ramp" in strategies_evaluated
    assert "random" in strategies_evaluated
    assert "fourier" in strategies_evaluated


# ── Test 7: Finite-Shot Measurement Sensitivity ──────────────────────────────

def test_shot_count_sensitivity():
    cfg = ShotAnalysisConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        depth_p=1,
        shot_counts=[128, 512],
        seed=42,
        n_trials_per_shot=2,
    )
    res = ShotCountAnalyzer.analyze_shots(config=cfg)
    assert len(res.evaluations) == 2
    assert res.evaluations[0].shot_count == 128
    assert res.evaluations[1].shot_count == 512
    assert res.evaluations[0].ci_lower_95 <= res.evaluations[0].mean_best_energy <= res.evaluations[0].ci_upper_95
    assert res.sampling_adequacy_threshold in [128, 512]
    assert len(res.scientific_summary) > 20


# ── Test 8: QUBO Penalty Parameter Sweeps ────────────────────────────────────

def test_penalty_sensitivity_sweep():
    cfg = PenaltyAnalysisConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        penalty_factors=[0.5, 2.0, 10.0],
        solver=OptimizationSolverType.HIGHS_MILP,
        seed=42,
    )
    res = PenaltySensitivityAnalyzer.analyze_penalties(config=cfg)
    assert len(res.points) == 3
    assert res.points[0].penalty_factor == 0.5
    assert res.points[1].penalty_factor == 2.0
    assert res.points[2].penalty_factor == 10.0
    assert res.recommended_penalty_range != ""
    # Condition number should be non-zero and finite
    assert res.points[0].condition_number > 0.0


# ── Test 9: Multi-Solver Head-to-Head Comparison ─────────────────────────────

def test_solver_comparison_engine():
    cfg = SolverComparisonConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        solvers=[
            OptimizationSolverType.BRUTE_FORCE,
            OptimizationSolverType.HIGHS_MILP,
            OptimizationSolverType.GREEDY,
            OptimizationSolverType.SIMULATED_ANNEALING,
            OptimizationSolverType.QAOA,
        ],
        qaoa_depth=1,
        shots=512,
        seed=42,
        n_seeds=1,
    )
    res = SolverComparisonEngine.compare_solvers(config=cfg)
    assert len(res.results) == 5
    assert res.ground_truth_energy is not None
    assert any(r.is_quantum for r in res.results)
    assert all(0.0 <= r.approximation_ratio <= 1.0 for r in res.results)


# ── Test 10: Solution Distribution Profiler ──────────────────────────────────

def test_solution_distribution_profiler():
    cfg = SolutionDistributionConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        qaoa_depth=1,
        shots=512,
        seed=42,
        top_k=8,
    )
    res = ApproximationQualityEngine.analyze_distribution(config=cfg)
    assert len(res.best_measured_bitstring) == 4
    assert len(res.most_frequent_bitstring) == 4
    assert res.feasible_probability_mass >= 0.0
    assert len(res.states) <= 8
    assert res.expected_circuit_energy >= res.best_measured_energy - 1e-4


# ── Test 11: Quantum Noise Channels ──────────────────────────────────────────

def test_noise_analyzer_channels():
    cfg = OptimizationNoiseConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        qaoa_depth=1,
        noise_types=[OptimizationNoiseType.DEPOLARIZING, OptimizationNoiseType.READOUT_ERROR],
        noise_strengths=[0.0, 0.02],
        shots=512,
        seed=42,
    )
    res = OptimizationNoiseAnalyzer.analyze_noise(config=cfg)
    assert len(res.evaluations) == 4
    assert res.ideal_ground_probability >= 0.0
    assert res.robustness_rating in ["ROBUST", "MODERATELY_ROBUST", "HIGHLY_FRAGILE"]


# ── Test 12: Critical Noise Threshold Detection ──────────────────────────────

def test_noise_critical_threshold():
    cfg = OptimizationNoiseConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        n_variables=4,
        qaoa_depth=1,
        noise_types=[OptimizationNoiseType.DEPOLARIZING],
        noise_strengths=[0.0, 0.01, 0.05],
        shots=512,
        seed=42,
    )
    res = OptimizationNoiseAnalyzer.analyze_noise(config=cfg)
    assert res.critical_noise_threshold > 0.0
    assert len(res.scientific_summary) > 20


# ── Test 13: Problem Size Scaling ────────────────────────────────────────────

def test_problem_scaling_engine():
    cfg = ScalingStudyConfig(
        problem_type=OptimizationProblemType.PORTFOLIO,
        variable_counts=[4, 6],
        solvers=[OptimizationSolverType.HIGHS_MILP, OptimizationSolverType.QAOA],
        qaoa_depth=1,
        shots=512,
        seed=42,
    )
    res = ProblemScalingEngine.run_scaling_study(config=cfg)
    assert len(res.points) == 4
    qaoa_pts = [p for p in res.points if p.is_quantum]
    assert len(qaoa_pts) == 2
    assert qaoa_pts[0].statevector_memory_bytes == (2 ** 4) * 16
    assert qaoa_pts[1].statevector_memory_bytes == (2 ** 6) * 16
    assert "exponential" in res.scaling_analysis.lower() or "growth" in res.scaling_analysis.lower()


# ── Test 14: Algorithmic Circuit Resource Profiler ───────────────────────────

def test_resource_profiler_limits():
    cfg = OptimizationResourceConfig(
        variable_counts=[4, 6],
        depth_range=[1, 2],
    )
    res = OptimizationResourceProfiler.profile_resources(config=cfg)
    assert len(res.records) == 4
    for rec in res.records:
        assert rec.qubits_allocated == rec.n_variables
        assert rec.parameter_count == 2 * rec.depth_p
        assert rec.two_qubit_gates > 0
        assert rec.statevector_memory_bytes == (2 ** rec.n_variables) * 16


# ── Test 15: Experiment Registry & Reproducibility Hashing ───────────────────

def test_experiment_registry_and_hashing():
    params = {"problem": "portfolio", "n": 6, "depth": 1, "shots": 1024}
    h1 = OptimizationExperimentRegistry.generate_reproducibility_hash(params)
    h2 = OptimizationExperimentRegistry.generate_reproducibility_hash(params)
    assert h1 == h2
    assert len(h1) == 64

    exp_id = OptimizationExperimentRegistry.register_experiment(
        experiment_type="test_study",
        problem_type="portfolio",
        n_variables=6,
        solvers_evaluated=["qaoa", "highs_milp"],
        best_solver="highs_milp",
        best_objective=-12.5,
        is_feasible=True,
        parameters=params,
        results={"energy": -12.5},
    )
    assert exp_id.startswith("opt_test_study_")

    rec = OptimizationExperimentRegistry.get_experiment(exp_id)
    assert rec is not None
    assert rec.problem_type == "portfolio"

    summaries = OptimizationExperimentRegistry.list_experiments()
    assert len(summaries) == 1
    assert summaries[0].experiment_id == exp_id


# ── Test 16: Publication-Grade 19-Section Optimization Research Report ───────

def test_report_generator_19_sections():
    rep = OptimizationReportGenerator.generate_report(
        experiment_id="exp_test_rep_1",
        problem_type="portfolio",
        n_variables=6,
        qubo_offset=5.5,
        best_sampled_solution="101010",
        best_sampled_energy=-15.2,
        expected_energy=-14.1,
        reference_energy=-15.2,
        reference_solver="SciPy HiGHS MILP",
    )
    assert isinstance(rep, OptimizationResearchReport)
    assert rep.problem_type == "portfolio"
    assert rep.problem_dimensions == 6
    assert rep.qubo_offset == 5.5
    assert rep.best_sampled_solution == "101010"
    assert len(rep.reproducibility_hash) == 64
    assert rep.outcome_verdict == "QAOA_GROUND_STATE_MATCHED_CLASSICAL_OPTIMUM"
    assert len(rep.limitations) >= 4
    assert "cpu simulation" in rep.limitations[0].lower()


# ── Test 17: FastAPI GET /api/optimization/research/health ────────────────────

def test_api_optimization_research_health():
    res = client.get("/api/optimization/research/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "OPERATIONAL"
    assert "qiskit_version" in data
    assert "portfolio" in data["supported_problem_types"]
    assert "qaoa" in data["supported_solvers"]
    assert "disclaimer" in data


# ── Test 18: FastAPI POST /run, GET /experiments, GET /reports/{id} ──────────

def test_api_optimization_research_run_and_get():
    payload = {
        "problem_type": "portfolio",
        "n_variables": 4,
        "qaoa_depth": 1,
        "shots": 512,
        "solvers": ["highs_milp", "qaoa"],
        "seed": 42,
    }
    run_res = client.post("/api/optimization/research/run", json=payload)
    assert run_res.status_code == 200
    rep_data = run_res.json()
    assert "report_id" in rep_data
    assert rep_data["problem_type"] == "portfolio"

    rep_id = rep_data["report_id"]
    get_rep = client.get(f"/api/optimization/research/reports/{rep_id}")
    assert get_rep.status_code == 200
    assert get_rep.json()["report_id"] == rep_id

    exps = client.get("/api/optimization/research/experiments")
    assert exps.status_code == 200
    assert len(exps.json()) >= 1


# ── Test 19: FastAPI Specialized Scientific Endpoints ────────────────────────

def test_api_optimization_research_submodules():
    # 1. Scaling
    r_scaling = client.post("/api/optimization/research/scaling", json={
        "problem_type": "portfolio",
        "variable_counts": [4],
        "solvers": ["highs_milp"],
        "shots": 256,
        "seed": 42,
    })
    assert r_scaling.status_code == 200
    assert len(r_scaling.json()["points"]) == 1

    # 2. QAOA Depth
    r_depth = client.post("/api/optimization/research/qaoa-depth", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "depth_range": [1],
        "strategies": ["linear_ramp"],
        "shots": 256,
        "maxiter": 10,
        "seed": 42,
    })
    assert r_depth.status_code == 200
    assert len(r_depth.json()["points"]) == 1

    # 3. Shot Analysis
    r_shots = client.post("/api/optimization/research/shot-analysis", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "depth_p": 1,
        "shot_counts": [256],
        "seed": 42,
        "n_trials_per_shot": 1,
    })
    assert r_shots.status_code == 200
    assert len(r_shots.json()["evaluations"]) == 1

    # 4. Penalty Analysis
    r_pen = client.post("/api/optimization/research/penalty-analysis", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "penalty_factors": [1.0, 5.0],
        "solver": "highs_milp",
        "seed": 42,
    })
    assert r_pen.status_code == 200
    assert len(r_pen.json()["points"]) == 2

    # 5. Solver Comparison
    r_comp = client.post("/api/optimization/research/solver-comparison", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "solvers": ["highs_milp"],
        "shots": 256,
        "seed": 42,
        "n_seeds": 1,
    })
    assert r_comp.status_code == 200
    assert len(r_comp.json()["results"]) == 1

    # 6. Solution Distribution
    r_dist = client.post("/api/optimization/research/solution-distribution", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "qaoa_depth": 1,
        "shots": 512,
        "seed": 42,
        "top_k": 4,
    })
    assert r_dist.status_code == 200
    assert "best_measured_energy" in r_dist.json()

    # 7. Noise Analysis
    r_noise = client.post("/api/optimization/research/noise-analysis", json={
        "problem_type": "portfolio",
        "n_variables": 4,
        "qaoa_depth": 1,
        "noise_types": ["depolarizing"],
        "noise_strengths": [0.0],
        "shots": 256,
        "seed": 42,
    })
    assert r_noise.status_code == 200
    assert len(r_noise.json()["evaluations"]) == 1

    # 8. Resource Analysis
    r_res = client.post("/api/optimization/research/resource-analysis", json={
        "variable_counts": [4],
        "depth_range": [1],
    })
    assert r_res.status_code == 200
    assert len(r_res.json()["records"]) == 1
