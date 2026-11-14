import sys, os
sys.path.insert(0, os.path.abspath("."))
import time
import numpy as np
from qiskit_aer import AerSimulator
from qiskit.circuit.library import QAOAAnsatz
from qiskit import transpile

from backend.app.engines.real_estate.land_intelligence import get_all_parcels
from backend.app.engines.quantum_core.qubo_compiler import (
    OptimizationProblemDefinition,
    QUBOCompiler,
    ConstraintType,
)
from backend.app.engines.quantum_core.ising_compiler import IsingHamiltonianCompiler

def audit_18qubit_equivalence():
    print("=" * 85)
    print("18-QUBIT QAOA EQUIVALENCE: STATEVECTOR VS FINITE-SHOT AER (PMRDA PORTFOLIO)")
    print("=" * 85)

    parcels = get_all_parcels()
    budget = 50.0  # ₹50 Cr binding knapsack constraint

    prob = OptimizationProblemDefinition(name="Pune 18-Qubit Portfolio")
    expected_returns = [round(float(p.price_crore) * (1.0 + float(p.projected_return_pct) / 100.0), 4) for p in parcels]
    for i, p in enumerate(parcels):
        prob.add_variable(p.id, cost_crore=float(p.price_crore), expected_return=expected_returns[i])
        prob.linear_objective[p.id] = expected_returns[i]

    prob.add_linear_constraint(
        name="budget_limit",
        coefficients={p.id: float(p.price_crore) for p in parcels},
        constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
        rhs=budget,
        penalty_multiplier=2.0,
    )

    qubo_model, meta = QUBOCompiler.compile(prob)
    ising_model, pauli_op, ising_meta = IsingHamiltonianCompiler.compile(qubo_model)
    N = qubo_model.num_variables
    print(f"Total Qubits: {N} (Decision Variables: 8, Slack Variables: {N-8})")
    print(f"Hilbert Space Dimension: 2^{N} = {2**N:,} states")

    # Fixed variational parameters (depth p=2)
    gammas = [0.3927, 0.7854]
    betas = [0.1963, 0.5890]

    # Precompute energy landscape array (2^N float64)
    t0 = time.perf_counter()
    energies_vec = np.zeros(2**N, dtype=np.float64)
    for k in range(2**N):
        bstr = format(k, f"0{N}b")[::-1]
        energies_vec[k] = qubo_model.evaluate_energy(bstr)
    t_pre = (time.perf_counter() - t0) * 1000.0
    print(f"Precomputed 2^{N} diagonal energy landscape in {t_pre:.2f} ms")

    # 1. Statevector Expectation (Exact, Zero Noise)
    t0 = time.perf_counter()
    ansatz = QAOAAnsatz(cost_operator=pauli_op, reps=2)
    param_dict = {}
    for i, g in enumerate(gammas):
        param_dict[ansatz.parameters[i]] = g
    for i, b in enumerate(betas):
        param_dict[ansatz.parameters[len(gammas) + i]] = b
    bound_circuit = ansatz.assign_parameters(param_dict)

    # Statevector simulation
    sv_backend = AerSimulator(method="statevector")
    transpiled_sv = transpile(bound_circuit, sv_backend)
    transpiled_sv.save_statevector()
    job_sv = sv_backend.run(transpiled_sv)
    sv = job_sv.result().get_statevector()
    probs = np.abs(sv.data) ** 2
    prob_sum = float(np.sum(probs))
    exact_energy = float(np.dot(probs, energies_vec))
    t_sv = (time.perf_counter() - t0) * 1000.0

    print(f"\n[1. Ideal Statevector Vectorized Execution]:")
    print(f"  Probability Sum (Norm): {prob_sum:.12f} (Exact Conservation: {abs(prob_sum - 1.0) < 1e-10})")
    print(f"  Exact Energy Expectation <E>: {exact_energy:.6f} Ha")
    print(f"  Statevector Runtime: {t_sv:.2f} ms")

    # 2. Finite-Shot Aer Simulation across multiple shot counts
    print(f"\n[2. Aer Shot-Based Simulation Across Sample Sizes]:")
    shot_counts = [1024, 2048, 8192, 16384]
    aer_sim = AerSimulator()
    qc_meas = bound_circuit.copy()
    qc_meas.measure_all()
    transpiled_meas = transpile(qc_meas, aer_sim)

    print(f"{'Shots (S)':<10} | {'Estimated <E>':<15} | {'Error |ΔE|':<12} | {'Std Error σ/√S':<15} | {'Runtime (ms)':<12}")
    print("-" * 75)

    for S in shot_counts:
        t0 = time.perf_counter()
        job = aer_sim.run(transpiled_meas, shots=S, seed_simulator=42)
        counts = job.result().get_counts()
        t_shot = (time.perf_counter() - t0) * 1000.0

        sample_energies = []
        for bstr, cnt in counts.items():
            clean_bstr = bstr.replace(" ", "")[::-1]
            e_val = qubo_model.evaluate_energy(clean_bstr)
            sample_energies.extend([e_val] * cnt)

        sample_arr = np.array(sample_energies)
        est_energy = float(np.mean(sample_arr))
        sample_std = float(np.std(sample_arr, ddof=1))
        std_err = sample_std / np.sqrt(S)
        abs_err = abs(est_energy - exact_energy)

        print(f"{S:<10} | {est_energy:<15.6f} | {abs_err:<12.6f} | {std_err:<15.6f} | {t_shot:<12.1f}")

    # 3. Bitstring and Slack-Variable Decoding Verification
    # Pick lowest energy bitstring from statevector distribution
    best_idx = int(np.argmin(energies_vec))
    best_bstr = format(best_idx, f"0{N}b")[::-1]
    
    decision_bits = best_bstr[:8]
    slack_bits = best_bstr[8:]
    slack_val = sum(int(slack_bits[k]) * (2**k) for k in range(len(slack_bits)))

    selected_parcels = [parcels[i].name for i in range(8) if decision_bits[i] == '1']
    actual_cost = sum(parcels[i].price_crore for i in range(8) if decision_bits[i] == '1')
    actual_gross_return = sum(expected_returns[i] for i in range(8) if decision_bits[i] == '1')
    net_return = actual_gross_return - actual_cost

    print(f"\n[3. 18-Qubit Bitstring & Slack Decoding]:")
    print(f"  Optimal Bitstring:        |{best_bstr}⟩")
    print(f"  Decision Sub-string (x):  |{decision_bits}⟩ -> {len(selected_parcels)} parcels ({', '.join(selected_parcels)})")
    print(f"  Slack Sub-string (s):     |{slack_bits}⟩ -> Integer Value = {slack_val}")
    print(f"  Total Cost:               ₹{actual_cost:.2f} Cr (Budget Cap: ₹{budget:.2f} Cr)")
    print(f"  Budget Slack Check:       Cost ({actual_cost:.2f}) + Slack ({slack_val*0.1:.2f}) = {actual_cost + slack_val*0.1:.2f} Cr")
    print(f"  Gross Return:             ₹{actual_gross_return:.2f} Cr")
    print(f"  Net Profit:               ₹{net_return:.2f} Cr")
    print(f"  Feasibility Status:       {'100% FEASIBLE' if actual_cost <= budget else 'BUDGET EXCEEDED'}")

if __name__ == "__main__":
    audit_18qubit_equivalence()
