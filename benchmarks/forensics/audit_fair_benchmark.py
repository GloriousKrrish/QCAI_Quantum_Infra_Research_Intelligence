import sys, os
sys.path.insert(0, os.path.abspath("."))
import time
import numpy as np

from backend.app.engines.real_estate.land_intelligence import get_all_parcels
from backend.app.engines.quantum_core.qubo_compiler import (
    OptimizationProblemDefinition,
    QUBOCompiler,
    ConstraintType,
)
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver
from backend.app.engines.quantum_core.classical_engine import ClassicalSolverEngine, SolverType
from backend.app.engines.quantum_core.qaoa_engine import QAOAExecutionEngine

def run_fair_benchmark():
    print("=================================================================")
    print("2. FAIR CLASSICAL VS QUANTUM BENCHMARK ACROSS FORMULATION TIERS")
    print("=================================================================")

    parcels = get_all_parcels()
    n = len(parcels)
    budget = 50.0  # ₹50 Cr binding budget

    print(f"Candidate Parcels: {n}")
    print(f"Budget Cap: ₹{budget:.1f} Cr")
    total_catalog_cost = sum(p.price_crore for p in parcels)
    print(f"Total Catalog Cost: ₹{total_catalog_cost:.2f} Cr (Binding: 50.0 < 94.7)")

    # ─────────────────────────────────────────────────────────────────
    # LEVEL A: NATIVE PROBLEM FORMULATION (n = 8 Binary Variables)
    # ─────────────────────────────────────────────────────────────────
    print("\n--- LEVEL A: NATIVE CONSTRAINED KNAPSACK FORMULATION (8 Variables) ---")
    
    # Precompute return: (price * (1 + projected_return_pct / 100))
    expected_returns = [round(float(p.price_crore) * (1.0 + float(p.projected_return_pct) / 100.0), 4) for p in parcels]

    # 1. Native Knapsack Dynamic Programming
    t0 = time.perf_counter()
    scale = 10  # 0.1 Cr resolution
    W = int(budget * scale)
    weights = [int(round(p.price_crore * scale)) for p in parcels]
    # Expected return in integer resolution for DP
    values = [int(round(ret * scale)) for ret in expected_returns]
    dp = [0] * (W + 1)
    keep = [[False] * (W + 1) for _ in range(n)]

    for i in range(n):
        w_i, v_i = weights[i], values[i]
        for w in range(W, w_i - 1, -1):
            if dp[w - w_i] + v_i > dp[w]:
                dp[w] = dp[w - w_i] + v_i
                keep[i][w] = True
    
    # Backtrack
    curr_w = W
    dp_selected = []
    for i in range(n - 1, -1, -1):
        if keep[i][curr_w]:
            dp_selected.append(i)
            curr_w -= weights[i]
    t1 = time.perf_counter()
    dp_time_ms = (t1 - t0) * 1000.0
    dp_cost = sum(parcels[i].price_crore for i in dp_selected)
    dp_ret = sum(expected_returns[i] for i in dp_selected)
    dp_bstr = "".join("1" if i in dp_selected else "0" for i in range(n))
    print(f"1. Knapsack Dynamic Programming: {dp_time_ms:.3f} ms | Cost: ₹{dp_cost:.2f} Cr | Return: ₹{dp_ret:.2f} Cr | Bits: {dp_bstr}")

    # 2. Native HiGHS MILP (Linear constraints, 8 variables)
    c_lin = np.array([-ret for ret in expected_returns], dtype=float)
    A_ub = np.array([[p.price_crore for p in parcels]], dtype=float)
    b_ub = np.array([budget], dtype=float)

    solver = HiGHSMILPSolver()
    t0 = time.perf_counter()
    milp_sol = solver.solve_linear_problem(c=c_lin, A_ub=A_ub, b_ub=b_ub)
    t1 = time.perf_counter()
    milp_native_time_ms = (t1 - t0) * 1000.0
    milp_cost = sum(p.price_crore for i, p in enumerate(parcels) if milp_sol.optimal_vector[i] == 1)
    milp_ret = sum(expected_returns[i] for i, p in enumerate(parcels) if milp_sol.optimal_vector[i] == 1)
    print(f"2. Native SciPy HiGHS MILP:     {milp_native_time_ms:.3f} ms | Cost: ₹{milp_cost:.2f} Cr | Return: ₹{milp_ret:.2f} Cr | Bits: {milp_sol.optimal_bitstring}")

    # 3. Native Brute Force (2^8 = 256 states)
    t0 = time.perf_counter()
    best_bf_val = -1.0
    best_bf_cost = 0.0
    best_bf_bits = ""
    for k in range(256):
        bstr = format(k, "08b")
        cost = sum(parcels[i].price_crore for i in range(8) if bstr[i] == '1')
        if cost <= budget:
            ret = sum(expected_returns[i] for i in range(8) if bstr[i] == '1')
            if ret > best_bf_val:
                best_bf_val = ret
                best_bf_cost = cost
                best_bf_bits = bstr
    t1 = time.perf_counter()
    bf_native_time_ms = (t1 - t0) * 1000.0
    print(f"3. Native Brute Force (2^8):    {bf_native_time_ms:.3f} ms | Cost: ₹{best_bf_cost:.2f} Cr | Return: ₹{best_bf_val:.2f} Cr | Bits: {best_bf_bits}")

    # ─────────────────────────────────────────────────────────────────
    # LEVEL B: COMPILED QUBO FORMULATION (N = 8 + Slacks Variables)
    # ─────────────────────────────────────────────────────────────────
    print("\n--- LEVEL B: COMPILED QUBO FORMULATION (Exact Same QUBO Matrix) ---")
    prob = OptimizationProblemDefinition(name="Pune Portfolio")
    for i, p in enumerate(parcels):
        prob.add_variable(p.id, cost_crore=p.price_crore, expected_return=expected_returns[i])
        prob.linear_objective[p.id] = expected_returns[i]
    
    prob.add_linear_constraint(
        name="budget_cap",
        coefficients={p.id: p.price_crore for p in parcels},
        constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
        rhs=budget,
        penalty_multiplier=2.0
    )
    qubo, meta = QUBOCompiler.compile(prob)
    N = qubo.num_variables
    print(f"QUBO Dimension: {N}x{N} (8 decision + {N-8} slack variables)")

    # 1. HiGHS on McCormick-linearized QUBO
    t0 = time.perf_counter()
    qubo_milp_sol = solver.solve_qubo(qubo)
    t1 = time.perf_counter()
    qubo_milp_time_ms = (t1 - t0) * 1000.0
    qubo_milp_energy = qubo.evaluate_energy(qubo_milp_sol.optimal_bitstring)
    print(f"1. HiGHS on McCormick QUBO:     {qubo_milp_time_ms:.3f} ms | Energy: {qubo_milp_energy:.2f} | Status: {qubo_milp_sol.status}")

    # 2. Simulated Annealing on QUBO
    t0 = time.perf_counter()
    sa_sol = ClassicalSolverEngine.solve(SolverType.SIMULATED_ANNEALING, qubo, seed=42)
    t1 = time.perf_counter()
    sa_time_ms = (t1 - t0) * 1000.0
    print(f"2. Simulated Annealing on QUBO: {sa_time_ms:.3f} ms | Energy: {sa_sol.energy:.2f} | Bits: {sa_sol.optimal_bitstring[:8]}...")

    # 3. QAOA on Qiskit Aer (Vectorized Statevector Expectation)
    qaoa_engine = QAOAExecutionEngine(depth_p=2, shots=2048, seed=42, use_statevector=True)
    t0 = time.perf_counter()
    qaoa_sol = qaoa_engine.solve(qubo)
    t1 = time.perf_counter()
    qaoa_time_ms = (t1 - t0) * 1000.0
    qaoa_energy = qaoa_sol.energy
    alpha = qaoa_energy / qubo_milp_energy if abs(qubo_milp_energy) > 1e-6 else 1.0
    print(f"3. QAOA on Qiskit Aer (p=2):   {qaoa_time_ms:.3f} ms | Energy: {qaoa_energy:.2f} | Alpha: {alpha:.4f} | Bits: {qaoa_sol.optimal_bitstring[:8]}...")

if __name__ == "__main__":
    run_fair_benchmark()
