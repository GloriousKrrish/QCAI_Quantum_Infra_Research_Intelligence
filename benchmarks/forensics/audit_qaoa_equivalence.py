import sys, os
sys.path.insert(0, os.path.abspath("."))
import time
import numpy as np
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from backend.app.engines.quantum_core.qubo_compiler import (
    OptimizationProblemDefinition,
    QUBOCompiler,
    ConstraintType,
)
from backend.app.engines.quantum_core.ising_compiler import IsingHamiltonianCompiler
from backend.app.engines.quantum_core.circuit_builder import QAOACircuitBuilder

def run_equivalence_audit():
    print("=================================================================")
    print("1. QAOA MATHEMATICAL EQUIVALENCE AUDIT: STATEVECTOR VS SHOT-BASED")
    print("=================================================================")

    # 1. Define a concrete 4-variable and 6-variable QUBO problem instance
    for n_vars in [4, 6]:
        print(f"\n--- Testing Instance N={n_vars} Variables ---")
        prob = OptimizationProblemDefinition(name=f"test_instance_{n_vars}")
        for i in range(n_vars):
            prob.add_variable(name=f"x_{i}", cost_crore=float(10 + i * 3), expected_return=float(15 + i * 5))
            prob.linear_objective[f"x_{i}"] = float(15 + i * 5)
        
        # Add budget inequality constraint
        coeffs = {f"x_{i}": float(10 + i * 3) for i in range(n_vars)}
        budget_limit = float(sum(10 + i * 3 for i in range(n_vars)) * 0.6)
        prob.add_linear_constraint(
            name="budget_cap",
            coefficients=coeffs,
            constraint_type=ConstraintType.LESS_THAN_OR_EQUAL,
            rhs=budget_limit,
            penalty_multiplier=5.0
        )

        qubo, meta = QUBOCompiler.compile(prob)
        n = qubo.num_variables
        print(f"Total QUBO variables (including slacks): {n}")

        ising, pauli_op, ising_meta = IsingHamiltonianCompiler.compile(qubo)
        builder = QAOACircuitBuilder(ising, depth_p=2)

        # Precompute vectorized energies
        energies_vec = np.empty(2**n, dtype=np.float64)
        for k in range(2**n):
            clean_bstr = format(k, f"0{n}b")[::-1]
            energies_vec[k] = qubo.evaluate_energy(clean_bstr)

        # Fixed variational parameter sets
        test_params = [
            (np.array([0.5, 0.8]), np.array([0.4, 0.2])),
            (np.array([1.2, 0.3]), np.array([0.7, 0.5])),
            (np.array([0.0, 0.0]), np.array([np.pi/4, np.pi/4])),
        ]

        backend = AerSimulator(seed_simulator=42)

        for p_idx, (cur_g, cur_b) in enumerate(test_params):
            # A. Statevector method (Ideal infinite-shot expectation)
            bound_qc_sv = builder.build_bound_circuit(cur_g, cur_b, with_measurements=False)
            sv = Statevector.from_instruction(bound_qc_sv)
            probs_sv = np.abs(sv.data) ** 2
            norm_sv = float(np.sum(probs_sv))
            exp_val_sv = float(np.dot(probs_sv, energies_vec))

            # B. Finite-shot estimation with S=1024, S=4096, S=16384
            shot_results = {}
            bound_qc_meas = builder.build_bound_circuit(cur_g, cur_b, with_measurements=True)

            for shots in [1024, 4096, 16384]:
                job = backend.run(bound_qc_meas, shots=shots)
                counts = job.result().get_counts()
                total = sum(counts.values()) or 1
                exp_val_shots = 0.0
                for bstr, cnt in counts.items():
                    clean_bstr = bstr[::-1]
                    exp_val_shots += (cnt / total) * qubo.evaluate_energy(clean_bstr)
                shot_results[shots] = exp_val_shots

            print(f"\n  Parameter Set {p_idx+1}: γ={cur_g.tolist()}, β={cur_b.tolist()}")
            print(f"    Statevector Norm Sum: {norm_sv:.12f} (Exact = 1.000000000000)")
            print(f"    Statevector Energy <E>_ideal : {exp_val_sv:.6f}")
            print(f"    Shot-based (S=1,024)  <E>_est: {shot_results[1024]:.6f} (Delta: {abs(shot_results[1024]-exp_val_sv):.4f})")
            print(f"    Shot-based (S=4,096)  <E>_est: {shot_results[4096]:.6f} (Delta: {abs(shot_results[4096]-exp_val_sv):.4f})")
            print(f"    Shot-based (S=16,384) <E>_est: {shot_results[16384]:.6f} (Delta: {abs(shot_results[16384]-exp_val_sv):.4f})")

            # Check convergence towards ideal as shots increase
            delta_1k = abs(shot_results[1024] - exp_val_sv)
            delta_16k = abs(shot_results[16384] - exp_val_sv)
            print(f"    -> Asymptotic Variance Reduction: Delta dropped from {delta_1k:.4f} to {delta_16k:.4f}")

            # Verify Bitstring Endianness between Statevector probabilities and Shot Counts
            top_sv_idx = int(np.argmax(probs_sv))
            top_sv_qiskit_bstr = format(top_sv_idx, f"0{n}b")
            top_sv_clean_bstr = top_sv_qiskit_bstr[::-1]

            # Highest sampled bitstring from 16384 shots
            job_high = backend.run(bound_qc_meas, shots=16384)
            high_counts = job_high.result().get_counts()
            top_shot_raw = max(high_counts, key=high_counts.get)
            top_shot_clean = top_shot_raw[::-1]

            print(f"    Top Basis State SV:  raw_qiskit='{top_sv_qiskit_bstr}', clean_reversed='{top_sv_clean_bstr}', prob={probs_sv[top_sv_idx]:.4f}")
            print(f"    Top Basis State Shot: raw_qiskit='{top_shot_raw}', clean_reversed='{top_shot_clean}', freq={high_counts[top_shot_raw]/16384:.4f}")

if __name__ == "__main__":
    run_equivalence_audit()
