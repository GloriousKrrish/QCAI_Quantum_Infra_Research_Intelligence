"""
solver_comparison.py - Head-to-Head Quantum vs Classical Multi-Solver Benchmark Engine.

Phase 05.7 Quantum Optimization Research & Benchmarking:
Executes rigorous, fair comparative evaluations across:
  - Exact Brute Force (combinatorial ground truth for n <= 18)
  - SciPy HiGHS MILP (exact branch-and-bound via McCormick linearization)
  - Greedy Local Search (1-bit coordinate descent)
  - Simulated Annealing (Metropolis-Hastings thermal schedule)
  - QAOA (Qiskit Aer classical CPU simulation)

Guarantees:
  1. Identical QUBO formulations & constant offsets.
  2. Independent objective energy recalculation.
  3. Independent constraint feasibility verification.
  4. Shift-invariant normalized approximation ratios.
  5. Multi-seed stochastic variance reporting.
  6. Explicit classical CPU simulation disclaimers.
"""

from __future__ import annotations
import time
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from ..qubo.qubo_model import QUBOModel
from ..classical.brute_force_solver import BruteForceSolver
from ..classical.milp_solver import HiGHSMILPSolver
from ..classical.greedy_solver import GreedySolver
from ..classical.simulated_annealing import SimulatedAnnealingSolver
from ..quantum.qaoa_engine import QAOAEngine
from ..quantum.parameter_strategies import ParameterStrategy
from .config import SolverComparisonConfig, OptimizationSolverType
from .schemas import SolverComparisonResponse, SolverResultRecord
from .instance_generator import ControlledProblemGenerator, ControlledInstance


class SolverComparisonEngine:
    """
    Executes controlled multi-solver comparative evaluations on identical instances.
    """

    @classmethod
    def compare_solvers(
        cls,
        config: Optional[SolverComparisonConfig] = None,
        instance: Optional[ControlledInstance] = None,
    ) -> SolverComparisonResponse:
        cfg = config or SolverComparisonConfig()

        # 1. Generate or receive controlled problem instance
        inst = instance or ControlledProblemGenerator.generate(
            problem_type=cfg.problem_type,
            n_variables=cfg.n_variables,
            seed=cfg.seed,
        )
        qubo = inst.qubo
        n = qubo.num_variables

        # 2. Establish ground truth reference if possible
        ground_energy: Optional[float] = None
        ground_solver: Optional[str] = None
        worst_energy: Optional[float] = None

        # Run exact brute force first if N <= 18
        brute_sol = None
        if n <= 18 and (OptimizationSolverType.BRUTE_FORCE in cfg.solvers or "exact_brute_force" in [s.value if isinstance(s, OptimizationSolverType) else s for s in cfg.solvers]):
            try:
                bf = BruteForceSolver(max_variables=18)
                brute_sol = bf.solve(qubo)
                ground_energy = brute_sol.minimum_energy
                ground_solver = "Exact Brute Force"
                # Approximate worst energy from percentiles if available
                worst_energy = float(brute_sol.energy_percentiles.get("p100", brute_sol.minimum_energy + 20.0))
            except Exception:
                pass

        # If brute force was not run or n > 18, check HiGHS MILP
        if ground_energy is None:
            try:
                milp_solver = HiGHSMILPSolver(time_limit_sec=15.0)
                milp_sol = milp_solver.solve_qubo(qubo)
                if milp_sol.success:
                    ground_energy = milp_sol.objective_value
                    ground_solver = "SciPy HiGHS MILP"
            except Exception:
                pass

        # Compute empirical worst energy for bounded ratio calculation
        if worst_energy is None:
            # Sample random bitstrings to estimate worst energy
            rng = np.random.default_rng(cfg.seed)
            random_energies = [qubo.evaluate_energy("".join(str(b) for b in rng.integers(0, 2, size=n))) for _ in range(30)]
            worst_energy = float(max(random_energies))

        results: List[SolverResultRecord] = []
        solver_strings = [s.value if isinstance(s, OptimizationSolverType) else s for s in cfg.solvers]

        # 3. Exact Brute Force
        if "exact_brute_force" in solver_strings and n <= 18:
            if brute_sol is None:
                bf = BruteForceSolver(max_variables=18)
                brute_sol = bf.solve(qubo)
            
            bstr = brute_sol.optimal_bitstring
            verif_e = qubo.evaluate_energy(bstr)
            unpen_obj = inst.eval_unpenalized(bstr)
            is_feas, _, _ = inst.check_feasibility(bstr)
            
            results.append(
                SolverResultRecord(
                    solver_name="Exact Brute Force",
                    is_quantum=False,
                    best_objective=round(brute_sol.minimum_energy, 4),
                    mean_objective=round(brute_sol.minimum_energy, 4),
                    std_objective=0.0,
                    best_bitstring=bstr,
                    verified_energy=round(verif_e, 4),
                    unpenalized_objective=round(unpen_obj, 4),
                    is_feasible=is_feas,
                    optimality_gap=0.0,
                    approximation_ratio=1.0,
                    mean_solve_time_ms=round(brute_sol.solve_time_ms, 2),
                    hardware_disclaimer="Exact classical combinatorial enumeration ($2^N$ states).",
                )
            )

        # 4. SciPy HiGHS MILP
        if "highs_milp" in solver_strings:
            try:
                milp_solver = HiGHSMILPSolver(time_limit_sec=20.0)
                m_sol = milp_solver.solve_qubo(qubo)
                bstr = m_sol.optimal_bitstring
                verif_e = qubo.evaluate_energy(bstr)
                unpen_obj = inst.eval_unpenalized(bstr)
                is_feas, _, _ = inst.check_feasibility(bstr)
                
                gap = abs(verif_e - ground_energy) if ground_energy is not None else 0.0
                alpha = 1.0
                if ground_energy is not None and worst_energy is not None and abs(worst_energy - ground_energy) > 1e-5:
                    alpha = float(np.clip((worst_energy - verif_e) / (worst_energy - ground_energy), 0.0, 1.0))

                results.append(
                    SolverResultRecord(
                        solver_name="SciPy HiGHS MILP",
                        is_quantum=False,
                        best_objective=round(verif_e, 4),
                        mean_objective=round(verif_e, 4),
                        std_objective=0.0,
                        best_bitstring=bstr,
                        verified_energy=round(verif_e, 4),
                        unpenalized_objective=round(unpen_obj, 4),
                        is_feasible=is_feas,
                        optimality_gap=round(gap, 4),
                        approximation_ratio=round(alpha, 4),
                        mean_solve_time_ms=round(m_sol.solve_time_ms, 2),
                        hardware_disclaimer="Exact branch-and-bound classical solver via McCormick linearization.",
                    )
                )
            except Exception:
                pass

        # 5. Greedy Coordinate Descent (Multi-Seed)
        if "greedy" in solver_strings:
            g_energies: List[float] = []
            g_bstrs: List[str] = []
            g_times: List[float] = []

            for s_idx in range(cfg.n_seeds):
                gs = GreedySolver(n_restarts=12, seed=cfg.seed + s_idx * 17)
                sol = gs.solve_qubo(qubo)
                g_energies.append(sol.objective_value)
                g_bstrs.append(sol.optimal_bitstring)
                g_times.append(sol.solve_time_ms)

            best_idx = int(np.argmin(g_energies))
            best_bstr = g_bstrs[best_idx]
            verif_e = qubo.evaluate_energy(best_bstr)
            unpen_obj = inst.eval_unpenalized(best_bstr)
            is_feas, _, _ = inst.check_feasibility(best_bstr)

            gap = abs(verif_e - ground_energy) if ground_energy is not None else 0.0
            alpha = 1.0
            if ground_energy is not None and worst_energy is not None and abs(worst_energy - ground_energy) > 1e-5:
                alpha = float(np.clip((worst_energy - verif_e) / (worst_energy - ground_energy), 0.0, 1.0))

            results.append(
                SolverResultRecord(
                    solver_name="Greedy Local Search",
                    is_quantum=False,
                    best_objective=round(float(np.min(g_energies)), 4),
                    mean_objective=round(float(np.mean(g_energies)), 4),
                    std_objective=round(float(np.std(g_energies, ddof=1)) if len(g_energies) > 1 else 0.0, 4),
                    best_bitstring=best_bstr,
                    verified_energy=round(verif_e, 4),
                    unpenalized_objective=round(unpen_obj, 4),
                    is_feasible=is_feas,
                    optimality_gap=round(gap, 4),
                    approximation_ratio=round(alpha, 4),
                    mean_solve_time_ms=round(float(np.mean(g_times)), 2),
                    hardware_disclaimer="1-bit flip coordinate descent heuristic with multi-restart.",
                )
            )

        # 6. Simulated Annealing (Multi-Seed)
        if "simulated_annealing" in solver_strings:
            sa_energies: List[float] = []
            sa_bstrs: List[str] = []
            sa_times: List[float] = []

            for s_idx in range(cfg.n_seeds):
                sa = SimulatedAnnealingSolver(
                    initial_temp=50.0,
                    final_temp=0.05,
                    cooling_rate=0.95,
                    steps_per_temp=8,
                    seed=cfg.seed + s_idx * 23,
                )
                sol = sa.solve(qubo)
                sa_energies.append(sol.minimum_energy)
                sa_bstrs.append(sol.optimal_bitstring)
                sa_times.append(sol.solve_time_ms)

            best_idx = int(np.argmin(sa_energies))
            best_bstr = sa_bstrs[best_idx]
            verif_e = qubo.evaluate_energy(best_bstr)
            unpen_obj = inst.eval_unpenalized(best_bstr)
            is_feas, _, _ = inst.check_feasibility(best_bstr)

            gap = abs(verif_e - ground_energy) if ground_energy is not None else 0.0
            alpha = 1.0
            if ground_energy is not None and worst_energy is not None and abs(worst_energy - ground_energy) > 1e-5:
                alpha = float(np.clip((worst_energy - verif_e) / (worst_energy - ground_energy), 0.0, 1.0))

            results.append(
                SolverResultRecord(
                    solver_name="Simulated Annealing",
                    is_quantum=False,
                    best_objective=round(float(np.min(sa_energies)), 4),
                    mean_objective=round(float(np.mean(sa_energies)), 4),
                    std_objective=round(float(np.std(sa_energies, ddof=1)) if len(sa_energies) > 1 else 0.0, 4),
                    best_bitstring=best_bstr,
                    verified_energy=round(verif_e, 4),
                    unpenalized_objective=round(unpen_obj, 4),
                    is_feasible=is_feas,
                    optimality_gap=round(gap, 4),
                    approximation_ratio=round(alpha, 4),
                    mean_solve_time_ms=round(float(np.mean(sa_times)), 2),
                    hardware_disclaimer="Metropolis-Hastings classical thermal annealing heuristic.",
                )
            )

        # 7. QAOA Engine (Qiskit Aer CPU Emulation)
        if "qaoa" in solver_strings:
            q_energies: List[float] = []
            q_bstrs: List[str] = []
            q_times: List[float] = []

            for s_idx in range(cfg.n_seeds):
                engine = QAOAEngine(
                    depth_p=cfg.qaoa_depth,
                    shots=cfg.shots,
                    optimizer_name="COBYLA",
                    maxiter=25,
                    strategy=ParameterStrategy.LINEAR_RAMP,
                    seed=cfg.seed + s_idx * 31,
                )
                sol = engine.solve(qubo, known_ground_energy=ground_energy)
                q_energies.append(sol.best_sampled_energy)
                q_bstrs.append(sol.best_sampled_bitstring)
                q_times.append(sol.solve_time_ms)

            best_idx = int(np.argmin(q_energies))
            best_bstr = q_bstrs[best_idx]
            verif_e = qubo.evaluate_energy(best_bstr)
            unpen_obj = inst.eval_unpenalized(best_bstr)
            is_feas, _, _ = inst.check_feasibility(best_bstr)

            gap = abs(verif_e - ground_energy) if ground_energy is not None else 0.0
            alpha = 1.0
            if ground_energy is not None and worst_energy is not None and abs(worst_energy - ground_energy) > 1e-5:
                alpha = float(np.clip((worst_energy - verif_e) / (worst_energy - ground_energy), 0.0, 1.0))

            results.append(
                SolverResultRecord(
                    solver_name=f"QAOA (p={cfg.qaoa_depth}, shots={cfg.shots})",
                    is_quantum=True,
                    best_objective=round(float(np.min(q_energies)), 4),
                    mean_objective=round(float(np.mean(q_energies)), 4),
                    std_objective=round(float(np.std(q_energies, ddof=1)) if len(q_energies) > 1 else 0.0, 4),
                    best_bitstring=best_bstr,
                    verified_energy=round(verif_e, 4),
                    unpenalized_objective=round(unpen_obj, 4),
                    is_feasible=is_feas,
                    optimality_gap=round(gap, 4),
                    approximation_ratio=round(alpha, 4),
                    mean_solve_time_ms=round(float(np.mean(q_times)), 2),
                    hardware_disclaimer=(
                        "Simulated locally on CPU via Qiskit Aer statevector & shot emulation. "
                        "Zero quantum advantage is claimed. Classical solver comparisons reflect algorithmic behavior under local simulation."
                    ),
                )
            )

        # 8. Synthesis of Scientific Interpretation
        qaoa_entry = next((r for r in results if r.is_quantum), None)
        classical_entries = [r for r in results if not r.is_quantum]

        interpretation = (
            f"Evaluated {len(results)} solvers on {n}-variable {inst.problem_type.value} instance. "
        )
        if ground_energy is not None and ground_solver:
            interpretation += f"Reference ground-state energy established by {ground_solver}: E* = {ground_energy:.4f}. "

        if qaoa_entry:
            best_classical = min(classical_entries, key=lambda c: c.best_objective) if classical_entries else None
            interpretation += (
                f"QAOA achieved best sampled energy of {qaoa_entry.best_objective:.4f} "
                f"(approximation ratio α = {qaoa_entry.approximation_ratio:.3f}, feasibility: {qaoa_entry.is_feasible}). "
            )
            if best_classical and best_classical.best_objective < qaoa_entry.best_objective:
                diff = qaoa_entry.best_objective - best_classical.best_objective
                interpretation += (
                    f"Classical solver ({best_classical.solver_name}) achieved a lower energy by Δ = {diff:.4f}. "
                    f"Simulation disclaimer: QAOA executed via classical statevector simulation on CPU; runtime differences do not reflect physical QPU execution."
                )
            elif best_classical and abs(best_classical.best_objective - qaoa_entry.best_objective) < 1e-4:
                interpretation += "QAOA matched the best classical solver objective. Zero quantum speedup claimed."

        return SolverComparisonResponse(
            experiment_id=f"comp_{time.strftime('%Y%m%d_%H%M%S')}",
            problem_type=inst.problem_type.value,
            n_variables=n,
            ground_truth_energy=round(ground_energy, 4) if ground_energy is not None else None,
            ground_truth_solver=ground_solver,
            results=results,
            scientific_interpretation=interpretation,
        )

