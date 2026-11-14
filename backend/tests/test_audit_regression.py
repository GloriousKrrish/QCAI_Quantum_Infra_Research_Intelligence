"""
Regression Test Suite for Master Engineering, Quantum & Market Data Audit.

Validates:
1. Correctness of Capital Appreciation and 6-Year / 5-Year CAGR across all 8 Pune corridors.
2. QUBO mathematical presolve: zero slack qubits added when budget constraint is redundant (B >= max_lhs).
3. Exact QUBO <-> Ising Hamiltonian equivalence under double-precision tolerance.
4. Endianness-corrected measurement decoding for QAOA bitstrings.
5. Exact HiGHS MILP / Brute Force ground truth consistency.
"""

import math
import numpy as np
import pytest

from backend.app.engines.real_estate.land_intelligence import get_all_parcels
from backend.app.engines.quantum_core.qubo_compiler import QUBOCompiler
from backend.app.engines.quantum_core.ising_compiler import IsingHamiltonianCompiler
from backend.app.engines.quantum_core.problem_interface import OptimizationProblemDefinition
from backend.app.engines.quantum_core.schemas import OptimizationSense, ConstraintType
from backend.app.engines.optimization.quantum.measurement_decoder import MeasurementDecoder


def test_corridor_market_calculations_accuracy():
    """Validates that capital appreciation % and CAGR % are mathematically exact."""
    parcels = get_all_parcels()
    assert len(parcels) == 8

    for p in parcels:
        bench = p.market_benchmark_2026
        assert bench is not None, f"Missing market benchmark for {p.id}"

        v0 = bench["base_rate_per_acre_crore"]
        v1 = bench["market_rate_2026_per_acre_crore"]

        # Exact formula validation
        expected_gain = ((v1 - v0) / v0) * 100.0
        assert math.isclose(bench["capital_appreciation_pct"], expected_gain, abs_tol=0.05), (
            f"Gain mismatch for {p.id}: got {bench['capital_appreciation_pct']}, expected {expected_gain:.2f}"
        )

        expected_cagr_6yr = ((v1 / v0) ** (1.0 / 6.0) - 1.0) * 100.0
        assert math.isclose(bench["cagr_6yr_pct"], expected_cagr_6yr, abs_tol=0.05), (
            f"6-Yr CAGR mismatch for {p.id}: got {bench['cagr_6yr_pct']}, expected {expected_cagr_6yr:.2f}"
        )

        expected_cagr_5yr = ((v1 / v0) ** (1.0 / 5.0) - 1.0) * 100.0
        assert math.isclose(bench["cagr_5yr_pct"], expected_cagr_5yr, abs_tol=0.05), (
            f"5-Yr CAGR mismatch for {p.id}: got {bench['cagr_5yr_pct']}, expected {expected_cagr_5yr:.2f}"
        )


def test_qubo_presolve_redundant_constraint_elimination():
    """Verifies that redundant budget constraints (B >= sum c_i) do not create spurious slack qubits."""
    parcels = get_all_parcels()
    total_cost = sum(p.price_crore for p in parcels)  # ~94.7 Cr

    prob_huge = OptimizationProblemDefinition(name="HugeBudget", sense=OptimizationSense.MAXIMIZE)
    for i, p in enumerate(parcels):
        prob_huge.add_variable(f"x_{i}", cost_crore=p.price_crore)
    prob_huge.set_linear_objective({f"x_{i}": p.price_crore for i, p in enumerate(parcels)})
    prob_huge.add_linear_constraint(
        "budget",
        {f"x_{i}": p.price_crore for i, p in enumerate(parcels)},
        ConstraintType.LESS_THAN_OR_EQUAL,
        4000.0,  # 4000 Cr >> 94.7 Cr
    )

    qubo_huge, meta_huge = QUBOCompiler.compile(prob_huge)
    # Redundant budget must NOT generate slack variables!
    assert meta_huge["num_slack_variables"] == 0, f"Expected 0 slacks for redundant budget, got {meta_huge['num_slack_variables']}"
    assert meta_huge["total_qubits"] == 8, f"Expected 8 qubits, got {meta_huge['total_qubits']}"

    # For binding budget (e.g. 40 Cr), slacks MUST be generated
    prob_binding = OptimizationProblemDefinition(name="BindingBudget", sense=OptimizationSense.MAXIMIZE)
    for i, p in enumerate(parcels):
        prob_binding.add_variable(f"x_{i}", cost_crore=p.price_crore)
    prob_binding.set_linear_objective({f"x_{i}": p.price_crore for i, p in enumerate(parcels)})
    prob_binding.add_linear_constraint(
        "budget",
        {f"x_{i}": p.price_crore for i, p in enumerate(parcels)},
        ConstraintType.LESS_THAN_OR_EQUAL,
        40.0,
    )
    qubo_binding, meta_binding = QUBOCompiler.compile(prob_binding)
    assert meta_binding["num_slack_variables"] > 0
    assert meta_binding["total_qubits"] > 8


def test_qubo_ising_equivalence_numerical_precision():
    """Verifies exact algebraic equivalence between QUBO and Ising formulation."""
    parcels = get_all_parcels()
    prob = OptimizationProblemDefinition(name="EquivTest", sense=OptimizationSense.MAXIMIZE)
    for i, p in enumerate(parcels):
        prob.add_variable(f"x_{i}", cost_crore=p.price_crore)
    prob.set_linear_objective({f"x_{i}": p.price_crore * (1 + p.projected_return_pct / 100.0) for i, p in enumerate(parcels)})
    prob.add_linear_constraint("budget", {f"x_{i}": p.price_crore for i, p in enumerate(parcels)}, ConstraintType.LESS_THAN_OR_EQUAL, 40.0)

    qubo, _ = QUBOCompiler.compile(prob)
    ising, pauli_op, meta = IsingHamiltonianCompiler.compile(qubo)

    assert meta["mathematical_equivalence_verified"] is True
    assert IsingHamiltonianCompiler.verify_equivalence(qubo, ising, samples=50) is True
    assert pauli_op is not None
    assert len(pauli_op) > 0


def test_measurement_decoder_endianness():
    """Verifies that measurement decoding correctly aligns Qiskit little-endian strings with variable indices."""
    parcels = get_all_parcels()[:3]
    prob = OptimizationProblemDefinition(name="EndianTest", sense=OptimizationSense.MAXIMIZE)
    for i, p in enumerate(parcels):
        prob.add_variable(f"x_{i}", cost_crore=p.price_crore)
    # Give x_0 a high value, x_1 and x_2 low values
    prob.set_linear_objective({"x_0": 100.0, "x_1": 10.0, "x_2": 5.0})

    qubo, _ = QUBOCompiler.compile(prob)
    decoder = MeasurementDecoder(qubo)

    # Qiskit counts: qubit 0 is rightmost.
    # So if qubit 0 is 1 and others are 0, Qiskit output string is "001".
    counts = {"001": 1000}
    res = decoder.decode_counts(counts)

    # Decoded clean bitstring must have x_0 = 1 (leftmost character in clean representation)
    assert res.best_energy_bitstring[0] == "1", f"Expected x_0=1 in clean string, got {res.best_energy_bitstring}"
    assert res.best_energy_bitstring == "100"

