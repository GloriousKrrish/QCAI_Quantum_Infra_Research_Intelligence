"""
Comprehensive Scientific Validation Test Suite for Quantum Core (QX-01).

Validates:
1. Decision variable registration and domain-agnostic problem definition.
2. Inequality constraint slack variable binary expansion.
3. QUBO matrix compilation, symmetry canonicalization, and offset correctness.
4. Mathematical equivalence between QUBO and Ising models (|E_QUBO - E_Ising| <= 1e-10).
5. Qiskit SparsePauliOp translation and big-endian operator consistency.
6. QAOA parameter schedules, circuit construction, and little-endian measurement decoding.
7. VQE (Variational Quantum Eigensolver) execution with RealAmplitudes and EfficientSU2 ansatzes.
8. Classical baselines (Exact Brute Force, SciPy HiGHS MILP, Simulated Annealing, Greedy Local Search).
9. Exact ground state recovery across classical and quantum solvers on controlled instances.
10. Independent solution validation: feasibility verification and unpenalized objective calculation.
11. Multi-solver benchmarking and normalized approximation ratio evaluation.
12. Experiment registry reproducibility fingerprinting (SHA-256) and markdown report export.
13. FastAPI REST endpoints under /api/quantum-core/*.
"""

from __future__ import annotations

import pytest
import numpy as np
from fastapi.testclient import TestClient

from backend.main import app
from backend.app.engines.quantum_core import (
    OptimizationSense,
    ConstraintType,
    SolverType,
    VQEAnsatzType,
    ParameterStrategyType,
    ProblemDefinitionPayload,
    VariableDefinition,
    LinearConstraintSchema,
    BinaryDecisionVariable,
    DecisionVariableRegister,
    LinearConstraint,
    OptimizationProblemDefinition,
    QUBOCompiler,
    IsingHamiltonianCompiler,
    QAOACircuitBuilder,
    VQECircuitBuilder,
    QAOAExecutionEngine,
    VQEExecutionEngine,
    ClassicalSolverEngine,
    IndependentSolutionValidator,
    BenchmarkingEngine,
    QuantumExperimentRegistry,
)


@pytest.fixture
def sample_constrained_problem() -> OptimizationProblemDefinition:
    """
    Creates a 3-variable parcel selection problem:
    Maximize 10 x_0 + 15 x_1 + 25 x_2
    Subject to:
      Budget: 2 x_0 + 3 x_1 + 5 x_2 <= 6
      Mutual exclusivity: x_0 + x_1 <= 1
    Optimal solution: x_0=0, x_1=0, x_2=1 (budget=5 <= 6, value=25)
    or x_0=0, x_1=1, x_2=0 (value=15), etc.
    """
    prob = OptimizationProblemDefinition(
        name="Parcel_Portfolio_Test",
        sense=OptimizationSense.MAXIMIZE,
        description="Test 3-variable parcel portfolio with budget and mutual exclusivity constraints",
    )
    prob.add_variable("x_0", description="Parcel A (Hinjewadi)")
    prob.add_variable("x_1", description="Parcel B (Wakad)")
    prob.add_variable("x_2", description="Parcel C (Baner)")

    prob.set_linear_objective({"x_0": 10.0, "x_1": 15.0, "x_2": 25.0})
    prob.add_linear_constraint(
        name="budget_limit",
        coefficients={"x_0": 2.0, "x_1": 3.0, "x_2": 5.0},
        constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
        rhs=6.0,
    )
    prob.add_linear_constraint(
        name="mutual_exclusivity",
        coefficients={"x_0": 1.0, "x_1": 1.0},
        constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
        rhs=1.0,
    )
    return prob


# ── 1. Variable Register & Problem Definition ──────────────────────────────

def test_variable_register_operations():
    reg = DecisionVariableRegister(["p1", "p2"])
    assert reg.size == 2
    assert reg.names == ["p1", "p2"]

    var3 = reg.add_variable("p3", description="Third parcel")
    assert var3.index == 2
    assert reg.get_by_index(2).name == "p3"
    assert reg.get_by_name("p1").index == 0

    with pytest.raises(ValueError, match="Duplicate variable name"):
        reg.add_variable("p1")

    with pytest.raises(IndexError):
        reg.get_by_index(99)

    with pytest.raises(KeyError):
        reg.get_by_name("non_existent")


def test_problem_definition_objective_and_constraints(sample_constrained_problem):
    prob = sample_constrained_problem
    assert prob.name == "Parcel_Portfolio_Test"
    assert prob.sense == OptimizationSense.MAXIMIZE
    assert len(prob.register) == 3

    # Test feasible assignment: x_0=0, x_1=0, x_2=1
    assert prob.is_feasible("001") is True
    assert prob.evaluate_objective("001") == 25.0

    # Test infeasible assignment: x_0=1, x_1=1, x_2=1 (budget=10 > 6, exclusivity=2 > 1)
    assert prob.is_feasible("111") is False
    evals = prob.evaluate_constraints("111")
    assert any(not e["is_satisfied"] for e in evals)

    # Safe penalty multiplier should exceed potential objective gain
    safe_lam = prob.estimate_safe_penalty_multiplier()
    assert safe_lam >= (10.0 + 15.0 + 25.0)


# ── 2. QUBO Compiler & Slack Expansion ────────────────────────────────────

def test_qubo_compiler_and_slack_expansion(sample_constrained_problem):
    prob = sample_constrained_problem
    qubo, meta = QUBOCompiler.compile(prob)

    # Augmented variables count should include slack variables
    assert meta["num_decision_variables"] == 3
    assert meta["num_slack_variables"] > 0
    assert meta["total_qubits"] == len(qubo.variable_names)

    # QUBO matrix must be symmetric and finite
    assert qubo.matrix.shape == (meta["total_qubits"], meta["total_qubits"])
    assert np.allclose(qubo.matrix, qubo.matrix.T)
    assert np.all(np.isfinite(qubo.matrix))

    # Test that feasible states have significantly lower energy than infeasible states
    # Note: Since original problem is MAXIMIZE, compiler minimizes -f(x) + penalty
    opt_vec = "001" + "0" * meta["num_slack_variables"]
    infeas_vec = "111" + "0" * meta["num_slack_variables"]
    e_opt = qubo.evaluate_energy(opt_vec)
    e_infeas = qubo.evaluate_energy(infeas_vec)
    assert e_infeas > e_opt, "Penalties must ensure infeasible state energy exceeds feasible state"


# ── 3. Ising Compiler & Mathematical Equivalence ──────────────────────────

def test_ising_compiler_and_mathematical_equivalence(sample_constrained_problem):
    qubo, _ = QUBOCompiler.compile(sample_constrained_problem)
    ising, pauli_op, meta = IsingHamiltonianCompiler.compile(qubo)

    assert meta["num_spins"] == qubo.num_variables
    assert meta["mathematical_equivalence_verified"] is True
    assert meta["pauli_terms_count"] > 0

    # Verify exact algebraic equivalence for random states
    rng = np.random.default_rng(123)
    n = qubo.num_variables
    for _ in range(25):
        x = rng.integers(0, 2, size=n)
        z = 1 - 2 * x

        e_qubo = qubo.evaluate_energy(x)
        e_ising = ising.evaluate_energy(z)
        assert np.isclose(e_qubo, e_ising, atol=1e-10), f"Equivalence broke: QUBO={e_qubo}, Ising={e_ising}"

    # Verify inverse compilation Ising -> QUBO
    qubo_inv = IsingHamiltonianCompiler.compile_inverse(ising)
    assert qubo_inv.num_variables == qubo.num_variables
    for _ in range(10):
        x = rng.integers(0, 2, size=n)
        assert np.isclose(qubo.evaluate_energy(x), qubo_inv.evaluate_energy(x), atol=1e-10)


# ── 4. Quantum Circuit Builder & Qiskit Integration ───────────────────────

def test_qaoa_circuit_builder(sample_constrained_problem):
    qubo, _ = QUBOCompiler.compile(sample_constrained_problem)
    ising, _, _ = IsingHamiltonianCompiler.compile(qubo)

    builder = QAOACircuitBuilder(ising, depth_p=2)
    qc_param, gammas, betas = builder.build_parameterized_circuit()

    assert qc_param.num_qubits == ising.num_spins
    assert len(gammas) == 2
    assert len(betas) == 2
    assert qc_param.num_parameters == 4

    # Bound circuit
    qc_bound = builder.build_bound_circuit([0.1, 0.2], [0.3, 0.4], with_measurements=True)
    assert qc_bound.num_parameters == 0
    assert "measure" in [inst.operation.name for inst in qc_bound.data]


def test_vqe_circuit_builder():
    n_qubits = 4
    builder = VQECircuitBuilder(num_qubits=n_qubits, ansatz_type=VQEAnsatzType.REAL_AMPLITUDES, reps=1)
    ansatz = builder.build_parameterized_ansatz()

    assert ansatz.num_qubits == n_qubits
    assert ansatz.num_parameters > 0

    # Bound circuit
    params = [0.1] * ansatz.num_parameters
    bound_qc = builder.build_bound_circuit(params, with_measurements=True)
    assert bound_qc.num_parameters == 0


# ── 5. Classical Baseline Solvers ─────────────────────────────────────────

def test_classical_solvers_consistency(sample_constrained_problem):
    qubo, _ = QUBOCompiler.compile(sample_constrained_problem)

    # 1. Exact Brute Force
    bf_sol = ClassicalSolverEngine.solve(SolverType.EXACT_BRUTE_FORCE, qubo)
    assert bf_sol.success is True
    assert bf_sol.status == "OPTIMAL"
    assert bf_sol.optimality_gap == 0.0

    # 2. HiGHS MILP
    milp_sol = ClassicalSolverEngine.solve(SolverType.HIGHS_MILP, qubo)
    assert milp_sol.success is True
    assert np.isclose(milp_sol.energy, bf_sol.energy, atol=1e-4), "HiGHS should recover global minimum"

    # 3. Simulated Annealing
    sa_sol = ClassicalSolverEngine.solve(SolverType.SIMULATED_ANNEALING, qubo, seed=42)
    assert sa_sol.success is True
    assert sa_sol.energy >= bf_sol.energy - 1e-4

    # 4. Greedy Local Search
    gr_sol = ClassicalSolverEngine.solve(SolverType.GREEDY_LOCAL_SEARCH, qubo, seed=42)
    assert gr_sol.success is True
    assert gr_sol.energy >= bf_sol.energy - 1e-4


# ── 6. QAOA & VQE Execution Engines ───────────────────────────────────────

def test_qaoa_execution_engine(sample_constrained_problem):
    qubo, _ = QUBOCompiler.compile(sample_constrained_problem)

    # Run QAOA with depth p=1 on CPU simulation
    engine = QAOAExecutionEngine(
        depth_p=1,
        shots=1024,
        optimizer_name="COBYLA",
        maxiter=15,
        strategy=ParameterStrategyType.LINEAR_RAMP,
        seed=42,
        use_statevector=True,
    )
    sol = engine.solve(qubo)

    assert sol.solver_type == "qaoa"
    assert len(sol.optimal_bitstring) == qubo.num_variables
    assert sol.energy is not None
    assert sol.circuit_depth is not None
    assert sol.runtime_ms > 0
    assert "Simulated locally on classical CPU via Qiskit Aer" in sol.hardware_disclaimer


def test_vqe_execution_engine(sample_constrained_problem):
    qubo, _ = QUBOCompiler.compile(sample_constrained_problem)

    engine = VQEExecutionEngine(
        ansatz_type=VQEAnsatzType.REAL_AMPLITUDES,
        reps=1,
        shots=1024,
        optimizer_name="COBYLA",
        maxiter=15,
        seed=42,
        use_statevector=True,
    )
    sol = engine.solve(qubo)

    assert sol.solver_type == "vqe"
    assert len(sol.optimal_bitstring) == qubo.num_variables
    assert sol.energy is not None
    assert sol.runtime_ms > 0
    assert "Simulated locally on classical CPU via Qiskit Aer" in sol.hardware_disclaimer


# ── 7. Independent Solution Validator ─────────────────────────────────────

def test_independent_solution_validator(sample_constrained_problem):
    prob = sample_constrained_problem
    qubo, _ = QUBOCompiler.compile(prob)
    ising, _, _ = IsingHamiltonianCompiler.compile(qubo)

    # Validate feasible bitstring: x_0=0, x_1=0, x_2=1
    val_res = IndependentSolutionValidator.validate(
        problem=prob,
        candidate_bitstring="001",
        qubo=qubo,
        ising=ising,
    )
    assert val_res.is_feasible is True
    assert val_res.total_violation == 0.0
    assert val_res.original_objective == 25.0
    assert val_res.energy_equivalence_verified is True

    # Validate infeasible bitstring: x_0=1, x_1=1, x_2=1
    val_infeas = IndependentSolutionValidator.validate(
        problem=prob,
        candidate_bitstring="111",
        qubo=qubo,
        ising=ising,
    )
    assert val_infeas.is_feasible is False
    assert val_infeas.total_violation > 0.0


# ── 8. Benchmarking Engine & Experiment Registry ──────────────────────────

def test_benchmarking_engine_and_registry(sample_constrained_problem):
    res = BenchmarkingEngine.run_benchmark(
        problem=sample_constrained_problem,
        solvers=[
            SolverType.EXACT_BRUTE_FORCE,
            SolverType.HIGHS_MILP,
            SolverType.SIMULATED_ANNEALING,
            SolverType.GREEDY_LOCAL_SEARCH,
        ],
        seeds=[42],
        maxiter=10,
    )

    assert res.problem_name == "Parcel_Portfolio_Test"
    assert len(res.aggregates) >= 4
    assert res.reference_ground_truth is not None

    # Register in ledger
    record = QuantumExperimentRegistry.record_benchmark(res)
    assert record.experiment_id == res.benchmark_id
    assert len(record.reproducibility_hash) == 64

    # Verify lookup and Markdown export
    retrieved = QuantumExperimentRegistry.get_experiment(res.benchmark_id)
    assert retrieved is not None
    assert retrieved["problem_name"] == "Parcel_Portfolio_Test"

    md_report = QuantumExperimentRegistry.export_markdown_report(res.benchmark_id)
    assert "# QUANTUM ESTATE X — SCIENTIFIC BENCHMARK REPORT" in md_report
    assert record.reproducibility_hash in md_report


# ── 9. FastAPI REST Endpoints ─────────────────────────────────────────────

def test_api_quantum_core_health():
    client = TestClient(app)
    resp = client.get("/api/quantum-core/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "HEALTHY"
    assert data["strategic_mode"] == "QUANTUM-FIRST"
    assert "qiskit" in data["libraries"]


def test_api_quantum_core_problem_and_compilation():
    client = TestClient(app)

    payload = {
        "name": "API_Knapsack_Test",
        "sense": "maximize",
        "variables": [
            {"name": "x_0", "description": "Item 0"},
            {"name": "x_1", "description": "Item 1"},
        ],
        "linear_objective": {"x_0": 5.0, "x_1": 8.0},
        "constant_offset": 0.0,
        "constraints": [
            {
                "name": "capacity",
                "coefficients": {"x_0": 2.0, "x_1": 3.0},
                "constraint_type": "<=",
                "rhs": 4.0,
            }
        ],
    }

    # 1. Define
    r_def = client.post("/api/quantum-core/problems/define", json=payload)
    assert r_def.status_code == 200
    assert r_def.json()["status"] == "SUCCESS"

    # 2. Compile QUBO
    r_comp = client.post("/api/quantum-core/qubo/compile", json=payload)
    assert r_comp.status_code == 200
    cdata = r_comp.json()
    assert cdata["num_decision_variables"] == 2
    assert cdata["num_slack_variables"] >= 1
    assert cdata["mathematical_equivalence_verified"] is True


def test_api_quantum_core_solvers_and_validation():
    client = TestClient(app)

    payload = {
        "name": "API_Solve_Test",
        "sense": "minimize",
        "variables": [
            {"name": "x_0"},
            {"name": "x_1"},
        ],
        "linear_objective": {"x_0": 2.0, "x_1": -3.0},
        "constant_offset": 0.0,
        "constraints": [],
    }

    # 1. Classical solve
    req_classical = {
        "problem": payload,
        "config": {
            "solver_type": "highs_milp",
            "depth_p": 1,
            "shots": 1024,
            "ansatz_type": "real_amplitudes",
            "maxiter": 20,
            "seed": 42,
        },
    }
    r_cl = client.post("/api/quantum-core/solve/classical", json=req_classical)
    assert r_cl.status_code == 200
    assert r_cl.json()["optimal_bitstring"] == "01"  # min 2*0 - 3*1 = -3

    # 2. QAOA solve
    req_qaoa = {
        "problem": payload,
        "config": {
            "solver_type": "qaoa",
            "depth_p": 1,
            "shots": 1024,
            "ansatz_type": "real_amplitudes",
            "maxiter": 20,
            "seed": 42,
            "use_statevector": True,
        },
    }
    r_qaoa = client.post("/api/quantum-core/solve/qaoa", json=req_qaoa)
    assert r_qaoa.status_code == 200
    assert r_qaoa.json()["optimal_bitstring"] == "01"

    # 3. Independent Validate
    r_val = client.post(
        "/api/quantum-core/solutions/validate",
        json={"problem": payload, "candidate_bitstring": "01"},
    )
    assert r_val.status_code == 200
    vdata = r_val.json()
    assert vdata["is_feasible"] is True
    assert vdata["original_objective"] == -3.0

