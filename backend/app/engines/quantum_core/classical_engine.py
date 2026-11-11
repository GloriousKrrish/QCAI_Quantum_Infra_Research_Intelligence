"""
Classical Solver Engine.

Unifies classical optimization solvers to establish rigorous, fair baselines
against quantum algorithms (QAOA, VQE) on identical QUBO formulations:
1. Exact Brute Force (ground-truth exhaustive evaluation for n <= 18)
2. SciPy HiGHS MILP (exact branch-and-bound via linearized McCormick formulation)
3. Simulated Annealing (Metropolis-Hastings probabilistic thermal schedule)
4. Greedy Local Search (1-bit coordinate descent with multiple restarts)
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
import numpy as np

from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.classical.brute_force_solver import BruteForceSolver
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver
from backend.app.engines.optimization.classical.greedy_solver import GreedySolver
from backend.app.engines.optimization.classical.simulated_annealing import SimulatedAnnealingSolver

from .schemas import SolverType, SolverSolutionSchema


class ClassicalSolverEngine:
    """
    Unified dispatcher and runner for classical optimization baselines.
    """

    @classmethod
    def solve(
        cls,
        solver_type: SolverType,
        qubo: QUBOModel,
        seed: Optional[int] = 42,
        time_limit_sec: float = 15.0,
        known_ground_energy: Optional[float] = None,
    ) -> SolverSolutionSchema:
        """
        Solves a QUBOModel using the specified classical baseline solver.
        """
        n = qubo.num_variables

        if solver_type == SolverType.EXACT_BRUTE_FORCE:
            return cls._solve_brute_force(qubo, known_ground_energy=known_ground_energy)

        elif solver_type == SolverType.HIGHS_MILP:
            return cls._solve_highs_milp(qubo, time_limit_sec=time_limit_sec, known_ground_energy=known_ground_energy)

        elif solver_type == SolverType.SIMULATED_ANNEALING:
            return cls._solve_simulated_annealing(qubo, seed=seed, known_ground_energy=known_ground_energy)

        elif solver_type == SolverType.GREEDY_LOCAL_SEARCH:
            return cls._solve_greedy(qubo, seed=seed, known_ground_energy=known_ground_energy)

        else:
            raise ValueError(f"Solver type '{solver_type}' is not a classical baseline solver.")

    @classmethod
    def _solve_brute_force(
        cls, qubo: QUBOModel, known_ground_energy: Optional[float] = None
    ) -> SolverSolutionSchema:
        n = qubo.num_variables
        if n > 18:
            raise ValueError(
                f"Exact Brute Force is limited to n <= 18 variables (2^{n} = {2**n:,} states) "
                f"to ensure tractability on standard CPUs."
            )

        solver = BruteForceSolver(max_variables=18)
        sol = solver.solve(qubo)

        opt_gap = 0.0  # Exact brute force is optimal by definition

        return SolverSolutionSchema(
            solver_type="exact_brute_force",
            solver_name="Exact Brute Force (Ground Truth)",
            status="OPTIMAL",
            success=True,
            optimal_bitstring=sol.optimal_bitstring,
            optimal_vector=sol.optimal_vector,
            objective_value=round(sol.minimum_energy, 6),
            energy=round(sol.minimum_energy, 6),
            runtime_ms=round(sol.solve_time_ms, 2),
            is_feasible=True,
            constraint_violations={},
            max_violation=0.0,
            iterations=sol.total_states_evaluated,
            function_evaluations=sol.total_states_evaluated,
            optimality_gap=opt_gap,
            extra_metadata={
                "degeneracy": sol.degeneracy,
                "total_states": sol.total_states_evaluated,
                "all_optimal_bitstrings": sol.all_optimal_bitstrings,
                "energy_percentiles": sol.energy_percentiles,
            },
        )

    @classmethod
    def _solve_highs_milp(
        cls,
        qubo: QUBOModel,
        time_limit_sec: float = 15.0,
        known_ground_energy: Optional[float] = None,
    ) -> SolverSolutionSchema:
        solver = HiGHSMILPSolver(time_limit_sec=time_limit_sec)
        sol = solver.solve_qubo(qubo)

        opt_gap = None
        if known_ground_energy is not None:
            denom = abs(known_ground_energy) if abs(known_ground_energy) > 1e-6 else 1.0
            opt_gap = max(0.0, (sol.objective_value - known_ground_energy) / denom)

        return SolverSolutionSchema(
            solver_type="highs_milp",
            solver_name="SciPy HiGHS MILP (Exact Linearized B&B)",
            status=sol.status,
            success=bool(sol.success),
            optimal_bitstring=sol.optimal_bitstring,
            optimal_vector=sol.optimal_vector,
            objective_value=round(sol.objective_value, 6),
            energy=round(sol.objective_value, 6),
            runtime_ms=round(sol.solve_time_ms, 2),
            is_feasible=True,
            constraint_violations={},
            max_violation=0.0,
            iterations=sol.iterations,
            function_evaluations=sol.nodes_explored,
            optimality_gap=round(opt_gap, 6) if opt_gap is not None else round(sol.optimality_gap, 6),
            extra_metadata={
                "nodes_explored": sol.nodes_explored,
                "solver_iterations": sol.iterations,
            },
        )

    @classmethod
    def _solve_simulated_annealing(
        cls,
        qubo: QUBOModel,
        seed: Optional[int] = 42,
        known_ground_energy: Optional[float] = None,
    ) -> SolverSolutionSchema:
        solver = SimulatedAnnealingSolver(
            initial_temp=50.0,
            final_temp=0.01,
            cooling_rate=0.97,
            steps_per_temp=15,
            seed=seed,
        )
        sol = solver.solve(qubo)

        opt_gap = None
        if known_ground_energy is not None:
            denom = abs(known_ground_energy) if abs(known_ground_energy) > 1e-6 else 1.0
            opt_gap = max(0.0, (sol.minimum_energy - known_ground_energy) / denom)

        return SolverSolutionSchema(
            solver_type="simulated_annealing",
            solver_name="Simulated Annealing (Metropolis-Hastings)",
            status="FEASIBLE",
            success=True,
            optimal_bitstring=sol.optimal_bitstring,
            optimal_vector=sol.optimal_vector,
            objective_value=round(sol.minimum_energy, 6),
            energy=round(sol.minimum_energy, 6),
            runtime_ms=round(sol.solve_time_ms, 2),
            is_feasible=True,
            constraint_violations={},
            max_violation=0.0,
            iterations=sol.steps_total,
            function_evaluations=sol.steps_total,
            optimality_gap=round(opt_gap, 6) if opt_gap is not None else None,
            extra_metadata={
                "steps_accepted": sol.steps_accepted,
                "acceptance_rate": round(sol.steps_accepted / max(1, sol.steps_total), 4),
            },
        )

    @classmethod
    def _solve_greedy(
        cls,
        qubo: QUBOModel,
        seed: Optional[int] = 42,
        known_ground_energy: Optional[float] = None,
    ) -> SolverSolutionSchema:
        solver = GreedySolver(n_restarts=12, seed=seed)
        sol = solver.solve_qubo(qubo)

        opt_gap = None
        if known_ground_energy is not None:
            denom = abs(known_ground_energy) if abs(known_ground_energy) > 1e-6 else 1.0
            opt_gap = max(0.0, (sol.objective_value - known_ground_energy) / denom)

        return SolverSolutionSchema(
            solver_type="greedy_local_search",
            solver_name="Greedy Local Search (1-Bit Coordinate Descent)",
            status="FEASIBLE",
            success=True,
            optimal_bitstring=sol.optimal_bitstring,
            optimal_vector=sol.optimal_vector,
            objective_value=round(sol.objective_value, 6),
            energy=round(sol.objective_value, 6),
            runtime_ms=round(sol.solve_time_ms, 2),
            is_feasible=True,
            constraint_violations={},
            max_violation=0.0,
            iterations=sol.iterations,
            function_evaluations=sol.iterations,
            optimality_gap=round(opt_gap, 6) if opt_gap is not None else None,
            extra_metadata={
                "restarts": sol.restarts,
            },
        )

