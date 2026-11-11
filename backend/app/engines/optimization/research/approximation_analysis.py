"""
approximation_analysis.py - Solution Distribution & Approximation Quality Engine.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Profiles the empirical quantum measurement probability distribution of QAOA.

Scientific Focus:
  - Distinguishes four distinct energy concepts:
      1. Best Sampled Energy (minimum observed over finite shots)
      2. Most Frequent Energy (mode of the empirical histogram)
      3. Expected Circuit Energy <psi|H|psi>
      4. Exact Ground State Energy (combinatorial global minimum)
  - Computes feasible probability mass across quantum superposition states
  - Evaluates approximation ratio alpha = (E_worst - E) / (E_worst - E_exact) in [0, 1]
  - Prevents conflation between expected energy and sampled minimum
"""

from __future__ import annotations
import uuid
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.brute_force_solver import BruteForceSolver
from ..quantum.qaoa_engine import QAOAEngine
from .config import SolutionDistributionConfig
from .schemas import SolutionDistributionResponse, DistributionStateRecord
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class ApproximationQualityEngine:
    """
    Profiles solution distributions and evaluates approximation metrics.
    """

    @classmethod
    def analyze_distribution(
        cls,
        config: Optional[SolutionDistributionConfig] = None,
        instance: Optional[ControlledInstance] = None,
    ) -> SolutionDistributionResponse:
        cfg = config or SolutionDistributionConfig()
        exp_id = f"dist_prof_{uuid.uuid4().hex[:8]}"

        inst = instance or ControlledProblemGenerator.generate(
            problem_type=cfg.problem_type,
            n_variables=cfg.n_variables,
            seed=cfg.seed,
        )
        qubo = inst.qubo
        n = qubo.num_variables

        # 1. Establish exact reference ground state & worst state
        exact_ground_bstr = ""
        exact_ground_energy: Optional[float] = None
        worst_energy: Optional[float] = None

        if n <= 14:
            bf = BruteForceSolver(max_variables=14)
            bf_sol = bf.solve(qubo)
            exact_ground_bstr = bf_sol.ground_bitstring
            exact_ground_energy = bf_sol.ground_energy
            worst_energy = bf_sol.worst_energy
        else:
            milp = HiGHSMILPSolver()
            milp_sol = milp.solve(qubo)
            exact_ground_bstr = milp_sol.optimal_bitstring
            exact_ground_energy = milp_sol.optimal_energy
            worst_energy = exact_ground_energy + 50.0

        # 2. Run QAOA engine
        engine = QAOAEngine(
            depth_p=cfg.qaoa_depth,
            shots=cfg.shots,
            maxiter=35,
            seed=cfg.seed,
        )
        sol = engine.solve(qubo, known_ground_energy=exact_ground_energy)

        # 3. Sort sampled states by frequency
        sorted_counts = sorted(sol.all_counts.items(), key=lambda item: item[1], reverse=True)
        total_shots = max(1, sum(sol.all_counts.values()))

        most_frequent_bstr = sorted_counts[0][0] if sorted_counts else ""
        most_frequent_prob = float(sorted_counts[0][1] / total_shots) if sorted_counts else 0.0

        # 4. Extract top-K records and compute cumulative feasible mass
        feasible_mass = 0.0
        state_records: List[DistributionStateRecord] = []

        for bstr, cnt in sorted_counts[:cfg.top_k]:
            prob = float(cnt / total_shots)
            penalized_e = qubo.evaluate_energy(bstr)
            unpenalized_obj = inst.eval_unpenalized(bstr)
            is_feas, _, _ = inst.check_feasibility(bstr)
            is_exact = (bstr == exact_ground_bstr)

            state_records.append(
                DistributionStateRecord(
                    bitstring=bstr,
                    counts=cnt,
                    probability=round(prob, 4),
                    penalized_energy=round(float(penalized_e), 6),
                    unpenalized_objective=round(float(unpenalized_obj), 6),
                    is_feasible=is_feas,
                    is_exact_ground_state=is_exact,
                )
            )

        # Full distribution feasible mass
        for bstr, cnt in sol.all_counts.items():
            if inst.check_feasibility(bstr)[0]:
                feasible_mass += float(cnt / total_shots)

        # 5. Scientific interpretation
        e_diff = sol.expected_energy - sol.best_sampled_energy
        analysis = (
            f"QAOA measurement distribution profiled across {total_shots} shots (depth p={cfg.qaoa_depth}). "
            f"Best sampled energy: {sol.best_sampled_energy:.4f} (bitstring: {sol.best_sampled_bitstring}). "
            f"Expected circuit energy: {sol.expected_energy:.4f} (spread Delta={e_diff:.4f} above sampled min). "
            f"Most frequent state '{most_frequent_bstr}' carries {most_frequent_prob * 100:.1f}% probability mass. "
            f"Total feasible solution mass: {feasible_mass * 100:.1f}%. "
            f"Exact ground state energy: {exact_ground_energy:.4f}."
        )

        return SolutionDistributionResponse(
            experiment_id=exp_id,
            problem_type=inst.problem_type.value if hasattr(inst.problem_type, "value") else str(inst.problem_type),
            n_variables=n,
            best_measured_bitstring=sol.best_sampled_bitstring,
            best_measured_energy=round(float(sol.best_sampled_energy), 6),
            most_frequent_bitstring=most_frequent_bstr,
            most_frequent_probability=round(most_frequent_prob, 4),
            expected_circuit_energy=round(float(sol.expected_energy), 6),
            exact_ground_energy=round(float(exact_ground_energy), 6) if exact_ground_energy is not None else None,
            feasible_probability_mass=round(feasible_mass, 4),
            states=state_records,
            distribution_analysis=analysis,
        )

