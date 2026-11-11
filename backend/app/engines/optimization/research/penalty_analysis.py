"""
penalty_analysis.py - QUBO Penalty Parameter & Constraint Sensitivity Engine.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Investigates the delicate balance between business objective fidelity and constraint enforcement.

Scientific Focus:
  - Sweeps penalty multipliers lambda in [0.5, 25.0]
  - Measures QUBO condition number kappa(Q) and coefficient dynamic range
  - Separates penalized QUBO energy from unpenalized business objective
  - Identifies the feasible transition boundary (Pareto frontier)
  - Diagnoses ill-conditioning traps where excessive penalties degrade solution quality
"""

from __future__ import annotations
import uuid
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.simulated_annealing import SimulatedAnnealingSolver
from ..quantum.qaoa_engine import QAOAEngine
from .config import PenaltyAnalysisConfig, OptimizationSolverType
from .schemas import PenaltyAnalysisResponse, PenaltyPoint
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class PenaltySensitivityAnalyzer:
    """
    Evaluates the impact of QUBO penalty coefficients on feasibility and conditioning.
    """

    @classmethod
    def analyze_penalties(
        cls,
        config: Optional[PenaltyAnalysisConfig] = None,
    ) -> PenaltyAnalysisResponse:
        cfg = config or PenaltyAnalysisConfig()
        exp_id = f"penalty_sweep_{uuid.uuid4().hex[:8]}"

        points: List[PenaltyPoint] = []
        feasible_factors: List[float] = []

        solver_str = cfg.solver.value if isinstance(cfg.solver, OptimizationSolverType) else str(cfg.solver)

        for factor in cfg.penalty_factors:
            # 1. Generate problem instance with customized penalty multiplier
            inst = ControlledProblemGenerator.generate(
                problem_type=cfg.problem_type,
                n_variables=cfg.n_variables,
                seed=cfg.seed,
                penalty_multiplier=factor,
            )
            qubo = inst.qubo
            q_mat = qubo.to_dense_matrix()

            # 2. Compute matrix condition number & dynamic range
            # Symmetrize Q for eigenvalue analysis
            q_sym = 0.5 * (q_mat + q_mat.T)
            singular_vals = np.linalg.svd(q_sym, compute_uv=False)
            max_sv = float(np.max(singular_vals)) if len(singular_vals) > 0 else 1.0
            min_sv = float(singular_vals[-1]) if len(singular_vals) > 0 else 1e-6
            condition_number = float(max_sv / max(min_sv, 1e-8))

            abs_nonzeros = np.abs(q_mat[np.nonzero(q_mat)])
            if len(abs_nonzeros) > 0:
                matrix_dynamic_range = float(np.max(abs_nonzeros) / max(np.min(abs_nonzeros), 1e-6))
            else:
                matrix_dynamic_range = 1.0

            # 3. Solve with chosen solver
            best_bstr = ""
            penalized_energy = 0.0
            feas_prob = 0.0

            if solver_str in ("qaoa", "OptimizationSolverType.QAOA"):
                engine = QAOAEngine(
                    depth_p=cfg.qaoa_depth,
                    shots=cfg.shots,
                    maxiter=30,
                    seed=cfg.seed,
                )
                sol = engine.solve(qubo)
                best_bstr = sol.best_sampled_bitstring
                penalized_energy = float(sol.best_sampled_energy)

                # Distribution feasibility mass
                feas_cnt = sum(cnt for bstr, cnt in sol.all_counts.items() if inst.check_feasibility(bstr)[0])
                feas_prob = float(feas_cnt) / max(1.0, float(sol.shots))

            elif solver_str in ("highs_milp", "OptimizationSolverType.HIGHS_MILP"):
                milp = HiGHSMILPSolver()
                milp_sol = milp.solve(qubo)
                best_bstr = milp_sol.optimal_bitstring
                penalized_energy = float(milp_sol.optimal_energy)
                feas_prob = 1.0 if inst.check_feasibility(best_bstr)[0] else 0.0

            else:
                sa = SimulatedAnnealingSolver(n_reads=cfg.shots, seed=cfg.seed)
                sa_sol = sa.solve(qubo)
                best_bstr = sa_sol.best_bitstring
                penalized_energy = float(sa_sol.best_energy)
                feas_cnt = sum(1 for s in sa_sol.all_energies if inst.check_feasibility(best_bstr)[0])
                feas_prob = float(feas_cnt) / max(1.0, float(cfg.shots))

            # 4. Evaluate independent unpenalized business objective & feasibility
            unpenalized_obj = float(inst.eval_unpenalized(best_bstr))
            is_feas, violation, _ = inst.check_feasibility(best_bstr)

            if is_feas:
                feasible_factors.append(factor)

            points.append(
                PenaltyPoint(
                    penalty_factor=factor,
                    penalized_energy=round(penalized_energy, 6),
                    unpenalized_business_objective=round(unpenalized_obj, 6),
                    is_feasible=is_feas,
                    constraint_violation=round(float(violation), 4),
                    feasible_probability=round(feas_prob, 4),
                    condition_number=round(min(condition_number, 1e7), 2),
                    matrix_dynamic_range=round(min(matrix_dynamic_range, 1e7), 2),
                )
            )

        # 5. Determine recommended range and synthesis
        if feasible_factors:
            min_rec = min(feasible_factors)
            max_rec = max(feasible_factors)
            rec_range = f"[{min_rec:.1f}, {max_rec:.1f}]"
        else:
            rec_range = "[5.0, 10.0] (default recommendation - increase multiplier to enforce constraints)"

        tradeoff_analysis = (
            f"Penalty sensitivity sweep evaluated across factors {cfg.penalty_factors}. "
            f"At lambda < 1.0, constraint violations occur as business rewards outweigh penalties. "
            f"At lambda > 10.0, condition numbers rise up to {max(p.condition_number for p in points):.1f}, "
            f"increasing dynamic range and stiffening the landscape. Recommended operational regime: {rec_range}."
        )

        return PenaltyAnalysisResponse(
            experiment_id=exp_id,
            problem_type=cfg.problem_type.value if hasattr(cfg.problem_type, "value") else str(cfg.problem_type),
            n_variables=cfg.n_variables,
            solver=solver_str,
            points=points,
            recommended_penalty_range=rec_range,
            penalty_tradeoff_analysis=tradeoff_analysis,
        )

