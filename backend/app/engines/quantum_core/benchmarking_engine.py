"""
Benchmarking Engine.

Provides standardized, fair multi-solver comparative evaluations:
- Simultaneous execution across Exact Brute Force, HiGHS MILP, Simulated Annealing,
  Greedy Local Search, QAOA, and VQE on identical problem instances.
- Independent feasibility and energy validation.
- Multi-seed statistical evaluations (mean, standard deviation, min, max).
- Shift-invariant normalized approximation ratio calculation.
- Explicit CPU simulation disclosures.
"""

from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List, Optional
import numpy as np

from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.qubo.qubo_ising_converter import IsingModel

from .schemas import (
    SolverType,
    SolverSolutionSchema,
    SolverBenchmarkAggregate,
    BenchmarkResponseSchema,
    VQEAnsatzType,
    ParameterStrategyType,
)
from .problem_interface import OptimizationProblemDefinition
from .qubo_compiler import QUBOCompiler
from .ising_compiler import IsingHamiltonianCompiler
from .classical_engine import ClassicalSolverEngine
from .qaoa_engine import QAOAExecutionEngine
from .vqe_engine import VQEExecutionEngine
from .solution_validator import IndependentSolutionValidator


class BenchmarkingEngine:
    """
    Coordinates multi-solver benchmarks and statistical aggregation.
    """

    @classmethod
    def run_benchmark(
        cls,
        problem: OptimizationProblemDefinition,
        solvers: Optional[List[SolverType]] = None,
        depth_p: int = 1,
        shots: int = 2048,
        seeds: Optional[List[int]] = None,
        maxiter: int = 40,
        ansatz_type: VQEAnsatzType = VQEAnsatzType.REAL_AMPLITUDES,
    ) -> BenchmarkResponseSchema:
        t0 = time.time()
        benchmark_id = f"bm_{uuid.uuid4().hex[:10]}"

        # 1. Compile Problem into Canonical QUBO & Ising
        qubo, comp_meta = QUBOCompiler.compile(problem)
        ising, pauli_op, ising_meta = IsingHamiltonianCompiler.compile(qubo)
        n = qubo.num_variables

        active_solvers = solvers or [
            SolverType.EXACT_BRUTE_FORCE if n <= 18 else SolverType.HIGHS_MILP,
            SolverType.HIGHS_MILP,
            SolverType.SIMULATED_ANNEALING,
            SolverType.GREEDY_LOCAL_SEARCH,
            SolverType.QAOA,
            SolverType.VQE,
        ]
        # Deduplicate
        seen = set()
        active_solvers = [s for s in active_solvers if not (s in seen or seen.add(s))]

        run_seeds = seeds or [42]

        # 2. Establish Ground Truth Reference (Brute Force if n <= 18, else HiGHS)
        ground_energy: Optional[float] = None
        ground_bitstring: Optional[str] = None
        ground_solver_name: Optional[str] = None

        if n <= 18:
            try:
                bf_sol = ClassicalSolverEngine.solve(SolverType.EXACT_BRUTE_FORCE, qubo)
                ground_energy = bf_sol.energy
                ground_bitstring = bf_sol.optimal_bitstring
                ground_solver_name = bf_sol.solver_name
            except Exception:
                pass

        if ground_energy is None:
            try:
                milp_sol = ClassicalSolverEngine.solve(SolverType.HIGHS_MILP, qubo)
                if milp_sol.success:
                    ground_energy = milp_sol.energy
                    ground_bitstring = milp_sol.optimal_bitstring
                    ground_solver_name = milp_sol.solver_name
            except Exception:
                pass

        # Estimate worst energy for shift-invariant approximation ratio
        rng = np.random.default_rng(42)
        sample_energies = [
            qubo.evaluate_energy("".join(str(b) for b in rng.integers(0, 2, size=n)))
            for _ in range(40)
        ]
        worst_energy = float(max(sample_energies))
        if ground_energy is not None and worst_energy <= ground_energy:
            worst_energy = ground_energy + 20.0

        # 3. Execute Solvers Across Seeds
        all_solutions: List[SolverSolutionSchema] = []
        solutions_by_solver: Dict[str, List[SolverSolutionSchema]] = {}

        for solver_type in active_solvers:
            solutions_by_solver[solver_type.value] = []

            for seed_val in run_seeds:
                sol: Optional[SolverSolutionSchema] = None

                try:
                    if solver_type in [
                        SolverType.EXACT_BRUTE_FORCE,
                        SolverType.HIGHS_MILP,
                        SolverType.SIMULATED_ANNEALING,
                        SolverType.GREEDY_LOCAL_SEARCH,
                    ]:
                        sol = ClassicalSolverEngine.solve(
                            solver_type=solver_type,
                            qubo=qubo,
                            seed=seed_val,
                            known_ground_energy=ground_energy,
                        )

                    elif solver_type == SolverType.QAOA:
                        qaoa_engine = QAOAExecutionEngine(
                            depth_p=depth_p,
                            shots=shots,
                            optimizer_name="COBYLA",
                            maxiter=maxiter,
                            strategy=ParameterStrategyType.LINEAR_RAMP,
                            seed=seed_val,
                            use_statevector=(n <= 14),
                        )
                        sol = qaoa_engine.solve(qubo, known_ground_energy=ground_energy)

                    elif solver_type == SolverType.VQE:
                        vqe_engine = VQEExecutionEngine(
                            ansatz_type=ansatz_type,
                            reps=1,
                            shots=shots,
                            optimizer_name="COBYLA",
                            maxiter=maxiter,
                            seed=seed_val,
                            use_statevector=(n <= 14),
                        )
                        sol = vqe_engine.solve(qubo, known_ground_energy=ground_energy)

                except Exception as err:
                    # Log solver failure transparently without crashing the entire suite
                    sol = SolverSolutionSchema(
                        solver_type=solver_type.value,
                        solver_name=f"{solver_type.value} (Failed)",
                        status="ERROR",
                        success=False,
                        optimal_bitstring="0" * n,
                        optimal_vector=[0] * n,
                        objective_value=float("inf"),
                        energy=float("inf"),
                        runtime_ms=0.0,
                        is_feasible=False,
                        extra_metadata={"error": str(err)},
                    )

                if sol is not None:
                    # Validate solution independently
                    val_res = IndependentSolutionValidator.validate(
                        problem=problem,
                        candidate_bitstring=sol.optimal_bitstring,
                        qubo=qubo,
                        ising=ising,
                        reference_ground_energy=ground_energy,
                    )
                    sol.is_feasible = val_res.is_feasible
                    sol.objective_value = val_res.original_objective
                    sol.optimality_gap = val_res.optimality_gap

                    all_solutions.append(sol)
                    solutions_by_solver[solver_type.value].append(sol)

        # 4. Compute Statistical Aggregates per Solver
        aggregates: List[SolverBenchmarkAggregate] = []
        for s_type_str, s_list in solutions_by_solver.items():
            valid_list = [s for s in s_list if s.success and s.energy != float("inf")]
            if not valid_list:
                continue

            obj_vals = [s.objective_value for s in valid_list]
            energies = [s.energy for s in valid_list]
            runtimes = [s.runtime_ms for s in valid_list]
            feasibles = [1.0 if s.is_feasible else 0.0 for s in valid_list]
            gaps = [s.optimality_gap for s in valid_list if s.optimality_gap is not None]

            # Shift-invariant normalized approximation ratio:
            # alpha = (E_worst - E_sol) / (E_worst - E_opt)
            approx_ratios = []
            if ground_energy is not None and worst_energy > ground_energy:
                denom = worst_energy - ground_energy
                for e in energies:
                    ar = (worst_energy - e) / denom
                    approx_ratios.append(max(0.0, min(1.0, ar)))

            mean_gap = float(np.mean(gaps)) if gaps else None
            mean_ar = float(np.mean(approx_ratios)) if approx_ratios else None

            agg = SolverBenchmarkAggregate(
                solver_type=s_type_str,
                solver_name=valid_list[0].solver_name,
                mean_objective=round(float(np.mean(obj_vals)), 4),
                best_objective=round(float(np.min(obj_vals)), 4),
                worst_objective=round(float(np.max(obj_vals)), 4),
                std_objective=round(float(np.std(obj_vals)), 4),
                mean_energy=round(float(np.mean(energies)), 4),
                feasibility_rate=round(float(np.mean(feasibles)), 4),
                mean_runtime_ms=round(float(np.mean(runtimes)), 2),
                mean_optimality_gap=round(mean_gap, 6) if mean_gap is not None else None,
                normalized_approximation_ratio=round(mean_ar, 4) if mean_ar is not None else None,
                runs_count=len(valid_list),
            )
            aggregates.append(agg)

        # 5. Determine Highlights
        fastest_solver = min(aggregates, key=lambda a: a.mean_runtime_ms).solver_name if aggregates else "N/A"
        best_obj_solver = min(aggregates, key=lambda a: a.best_objective).solver_name if aggregates else "N/A"

        ref_info = None
        if ground_energy is not None:
            ref_info = {
                "ground_energy": round(ground_energy, 6),
                "ground_bitstring": ground_bitstring,
                "solver": ground_solver_name,
            }

        return BenchmarkResponseSchema(
            benchmark_id=benchmark_id,
            problem_name=problem.name,
            num_variables=n,
            reference_ground_truth=ref_info,
            results=all_solutions,
            aggregates=aggregates,
            fastest_solver=fastest_solver,
            best_objective_solver=best_obj_solver,
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        )

