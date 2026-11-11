"""
depth_analysis.py - Empirical Depth Scaling and Parameter Strategy Research Engine.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Systematically investigates QAOA performance across circuit depth p in [1, 5]
and variational parameter initialization strategies (linear ramp, random, fourier).

Measures:
  - Best sampled energy vs expected statevector energy
  - Exact reference ground energy and normalized approximation ratio
  - Feasibility probability mass across sampled measurement distributions
  - Circuit depth, 2-qubit CNOT/RZZ gate scaling, and runtime overhead
  - Empirical optimal depth recommendations
"""

from __future__ import annotations
import uuid
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.brute_force_solver import BruteForceSolver
from ..quantum.qaoa_engine import QAOAEngine
from ..quantum.parameter_strategies import ParameterStrategy
from .config import QAOADepthConfig, QAOAStrategyType, OptimizationProblemType
from .schemas import QAOADepthStudyResponse, DepthTrajectoryPoint
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class QAOADepthAnalyzer:
    """
    Evaluates QAOA circuit depth scaling and initialization schedules.
    """

    @classmethod
    def analyze_depth(
        cls,
        config: Optional[QAOADepthConfig] = None,
        instance: Optional[ControlledInstance] = None,
    ) -> QAOADepthStudyResponse:
        cfg = config or QAOADepthConfig()
        exp_id = f"qaoa_depth_{uuid.uuid4().hex[:8]}"

        inst = instance or ControlledProblemGenerator.generate(
            problem_type=cfg.problem_type,
            n_variables=cfg.n_variables,
            seed=cfg.seed,
        )
        qubo = inst.qubo
        n = qubo.num_variables

        # 1. Establish reference exact ground energy
        ref_energy: float = 0.0
        worst_energy: float = 0.0

        if n <= 14:
            bf = BruteForceSolver(max_variables=14)
            bf_sol = bf.solve(qubo)
            ref_energy = bf_sol.ground_energy
            worst_energy = bf_sol.worst_energy
        else:
            milp = HiGHSMILPSolver()
            milp_sol = milp.solve(qubo)
            ref_energy = milp_sol.optimal_energy
            worst_energy = ref_energy + 50.0  # Safe fallback span

        points: List[DepthTrajectoryPoint] = []
        best_overall_ratio = -1.0
        optimal_p = 1

        strategy_map = {
            QAOAStrategyType.LINEAR_RAMP: ParameterStrategy.LINEAR_RAMP,
            QAOAStrategyType.RANDOM: ParameterStrategy.RANDOM,
            QAOAStrategyType.FOURIER: ParameterStrategy.FOURIER,
            "linear_ramp": ParameterStrategy.LINEAR_RAMP,
            "random": ParameterStrategy.RANDOM,
            "fourier": ParameterStrategy.FOURIER,
        }

        # 2. Iterate across depth range and parameter strategies
        for p in cfg.depth_range:
            for strat_key in cfg.strategies:
                strat_enum = strategy_map.get(strat_key, ParameterStrategy.LINEAR_RAMP)
                strat_name = strat_enum.value

                engine = QAOAEngine(
                    depth_p=p,
                    shots=cfg.shots,
                    optimizer_name=cfg.optimizer_name,
                    maxiter=cfg.maxiter,
                    strategy=strat_enum,
                    seed=cfg.seed,
                )

                sol = engine.solve(qubo, known_ground_energy=ref_energy)

                # Feasibility of best sampled bitstring & overall distribution mass
                best_bstr = sol.best_sampled_bitstring
                is_best_feas, _, _ = inst.check_feasibility(best_bstr)

                feasible_counts = 0
                for bstr, cnt in sol.all_counts.items():
                    if inst.check_feasibility(bstr)[0]:
                        feasible_counts += cnt
                feasibility_prob = float(feasible_counts) / max(1.0, float(sol.shots))

                # Shift-invariant normalized approximation ratio: (worst - E) / (worst - ground)
                denom = worst_energy - ref_energy
                if denom > 1e-6:
                    approx_ratio = float(np.clip((worst_energy - sol.best_sampled_energy) / denom, 0.0, 1.0))
                else:
                    approx_ratio = sol.approximation_ratio if sol.approximation_ratio is not None else 1.0

                if approx_ratio > best_overall_ratio:
                    best_overall_ratio = approx_ratio
                    optimal_p = p

                c_meta = sol.circuit_metadata
                circuit_depth = int(c_meta.get("circuit_depth", p * 4))
                total_gates = int(c_meta.get("total_gates", p * (n + n * (n - 1) // 2)))
                two_qubit_gates = int(c_meta.get("two_qubit_gates", p * (n * (n - 1) // 2)))

                pt = DepthTrajectoryPoint(
                    depth_p=p,
                    strategy=strat_name,
                    best_sampled_energy=round(float(sol.best_sampled_energy), 6),
                    expected_energy=round(float(sol.expected_energy), 6),
                    reference_energy=round(float(ref_energy), 6),
                    approximation_ratio=round(approx_ratio, 4),
                    feasibility_probability=round(feasibility_prob, 4),
                    ground_state_probability=round(float(sol.ground_state_probability), 4),
                    iterations=sol.iterations,
                    circuit_evaluations=len(sol.trajectory),
                    circuit_depth=circuit_depth,
                    total_gates=total_gates,
                    two_qubit_gates=two_qubit_gates,
                    solve_time_ms=round(float(sol.solve_time_ms), 2),
                )
                points.append(pt)

        # 3. Scientific depth scaling interpretation
        p_groups: Dict[int, List[float]] = {}
        for pt in points:
            p_groups.setdefault(pt.depth_p, []).append(pt.approximation_ratio)

        analysis_parts = [
            f"QAOA Depth Study executed across p in {cfg.depth_range} with {len(cfg.strategies)} parameter strategies.",
        ]
        for dp, ratios in p_groups.items():
            analysis_parts.append(f"Depth p={dp}: Mean approximation ratio = {np.mean(ratios):.3f} (max={np.max(ratios):.3f}).")

        if len(p_groups) > 1:
            first_p = min(p_groups.keys())
            last_p = max(p_groups.keys())
            gain = np.mean(p_groups[last_p]) - np.mean(p_groups[first_p])
            analysis_parts.append(
                f"Empirical ratio difference from p={first_p} to p={last_p}: {gain:+.3f}. "
                f"Recommended operational depth for current problem scale is p={optimal_p}."
            )
        depth_scaling_analysis = " ".join(analysis_parts)

        return QAOADepthStudyResponse(
            experiment_id=exp_id,
            problem_type=inst.problem_type.value if hasattr(inst.problem_type, "value") else str(inst.problem_type),
            n_variables=n,
            points=points,
            depth_scaling_analysis=depth_scaling_analysis,
            optimal_depth_recommendation=optimal_p,
        )

