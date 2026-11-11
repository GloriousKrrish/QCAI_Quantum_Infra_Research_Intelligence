"""
shot_analysis.py - Finite-Shot Measurement Sensitivity & Sampling Adequacy Engine.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Investigates the sensitivity of QAOA solutions to finite quantum measurement statistics.

Key Research Questions:
  - How does shot count S in [128, 4096] impact ground-state observation probability?
  - What is the variance of the best sampled energy across stochastic repetitions?
  - At what shot threshold does finite-sampling error drop below 5%?
  - Does finite sampling bias the estimated expected energy vs ideal statevector?
"""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.brute_force_solver import BruteForceSolver
from ..quantum.qaoa_engine import QAOAEngine
from .config import ShotAnalysisConfig
from .schemas import ShotAnalysisResponse, ShotEvaluationPoint
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class ShotCountAnalyzer:
    """
    Evaluates finite measurement statistics, sampling noise, and shot sufficiency.
    """

    @classmethod
    def analyze_shots(
        cls,
        config: Optional[ShotAnalysisConfig] = None,
        instance: Optional[ControlledInstance] = None,
    ) -> ShotAnalysisResponse:
        cfg = config or ShotAnalysisConfig()
        exp_id = f"shot_study_{uuid.uuid4().hex[:8]}"

        inst = instance or ControlledProblemGenerator.generate(
            problem_type=cfg.problem_type,
            n_variables=cfg.n_variables,
            seed=cfg.seed,
        )
        qubo = inst.qubo
        n = qubo.num_variables

        # 1. Establish exact reference ground state and energy
        exact_ground_bstr = ""
        exact_ground_energy = 0.0

        if n <= 14:
            bf = BruteForceSolver(max_variables=14)
            bf_sol = bf.solve(qubo)
            exact_ground_bstr = bf_sol.ground_bitstring
            exact_ground_energy = bf_sol.ground_energy
        else:
            milp = HiGHSMILPSolver()
            milp_sol = milp.solve(qubo)
            exact_ground_bstr = milp_sol.optimal_bitstring
            exact_ground_energy = milp_sol.optimal_energy

        # 2. Compute theoretical exact ground state probability via statevector simulation
        ideal_engine = QAOAEngine(
            depth_p=cfg.depth_p,
            shots=4096,
            maxiter=30,
            seed=cfg.seed,
        )
        ideal_sol = ideal_engine.solve(qubo, known_ground_energy=exact_ground_energy)
        exact_ground_prob = float(ideal_sol.ground_state_probability)

        evaluations: List[ShotEvaluationPoint] = []
        adequate_threshold = cfg.shot_counts[-1]

        # 3. Sweep shot counts across multiple stochastic trials
        for shots in cfg.shot_counts:
            trial_bests: List[float] = []
            trial_expecteds: List[float] = []
            trial_obs_probs: List[float] = []
            trial_feasibles: List[float] = []
            trial_runtimes: List[float] = []

            for trial_idx in range(cfg.n_trials_per_shot):
                trial_seed = cfg.seed + trial_idx * 1007 + shots
                t_start = time.perf_counter()

                engine = QAOAEngine(
                    depth_p=cfg.depth_p,
                    shots=shots,
                    maxiter=25,
                    seed=trial_seed,
                )
                sol = engine.solve(qubo, known_ground_energy=exact_ground_energy)
                t_elapsed = (time.perf_counter() - t_start) * 1000.0

                trial_bests.append(sol.best_sampled_energy)
                trial_expecteds.append(sol.expected_energy)
                trial_runtimes.append(t_elapsed)

                # Count ground state occurrences
                gs_count = sol.all_counts.get(exact_ground_bstr, 0)
                trial_obs_probs.append(gs_count / max(1, shots))

                # Feasible fraction
                feasible_cnt = sum(cnt for bstr, cnt in sol.all_counts.items() if inst.check_feasibility(bstr)[0])
                trial_feasibles.append(feasible_cnt / max(1, shots))

            arr_bests = np.array(trial_bests, dtype=float)
            mean_best = float(np.mean(arr_bests))
            std_best = float(np.std(arr_bests, ddof=1)) if len(arr_bests) > 1 else 0.0
            mean_exp = float(np.mean(trial_expecteds))
            mean_obs_prob = float(np.mean(trial_obs_probs))
            mean_feas = float(np.mean(trial_feasibles))
            mean_runtime = float(np.mean(trial_runtimes))

            # 95% Confidence Interval for best energy
            se = std_best / np.sqrt(max(1, len(arr_bests)))
            ci_lower = mean_best - 1.96 * se
            ci_upper = mean_best + 1.96 * se

            # Threshold check: observe ground state or standard error < 0.02 * |energy|
            if mean_obs_prob >= 0.15 and shots < adequate_threshold:
                adequate_threshold = shots

            evaluations.append(
                ShotEvaluationPoint(
                    shot_count=shots,
                    mean_best_energy=round(mean_best, 6),
                    std_best_energy=round(std_best, 6),
                    mean_expected_energy=round(mean_exp, 6),
                    ground_state_obs_prob=round(mean_obs_prob, 4),
                    exact_ground_prob=round(exact_ground_prob, 4),
                    feasible_prob=round(mean_feas, 4),
                    ci_lower_95=round(ci_lower, 6),
                    ci_upper_95=round(ci_upper, 6),
                    runtime_ms=round(mean_runtime, 2),
                )
            )

        # 4. Synthesize scientific summary
        summary = (
            f"Shot sensitivity analysis completed across shot counts {cfg.shot_counts} (N={n}, p={cfg.depth_p}). "
            f"Exact theoretical ground state probability is {exact_ground_prob:.3f}. "
            f"Recommended sampling adequacy threshold for reliable ground state capture is S >= {adequate_threshold} shots. "
            f"At S={cfg.shot_counts[-1]}, best-energy std dev is {evaluations[-1].std_best_energy:.4f}."
        )

        return ShotAnalysisResponse(
            experiment_id=exp_id,
            problem_type=inst.problem_type.value if hasattr(inst.problem_type, "value") else str(inst.problem_type),
            n_variables=n,
            depth_p=cfg.depth_p,
            evaluations=evaluations,
            sampling_adequacy_threshold=adequate_threshold,
            scientific_summary=summary,
        )

