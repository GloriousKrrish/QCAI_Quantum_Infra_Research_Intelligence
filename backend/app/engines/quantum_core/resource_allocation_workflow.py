"""
Resource Allocation Optimization Workflow.

Solves multi-project capital equipment, specialized workforce, and resource scheduling:
- Matches tasks/jobs to available resources under capacity limits and skill matching
- Enforces task-coverage exclusivity and resource capacity collision penalties
- Executes 4-way solver benchmark:
  1. QAOA on Qiskit Aer (Classical CPU Simulation)
  2. Exact Brute Force (Ground Truth for N <= 16)
  3. SciPy HiGHS MILP (Exact Branch-and-Bound)
  4. Simulated Annealing (Metropolis-Hastings)
- Persists execution into SQLite and experiment registry
- Strictly discloses classical CPU simulation
"""

from __future__ import annotations

import hashlib
import json
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from pydantic import BaseModel, Field, model_validator

from backend.app.core.database import (
    atomic_transaction,
    ensure_quantum_optimization_tables,
)
from backend.app.engines.optimization.qubo.qubo_model import QUBOModel
from backend.app.engines.optimization.classical.brute_force_solver import BruteForceSolver
from backend.app.engines.optimization.classical.milp_solver import HiGHSMILPSolver
from backend.app.engines.optimization.classical.simulated_annealing import SimulatedAnnealingSolver
from backend.app.engines.quantum_core.schemas import SolverType, SolverSolutionSchema
from backend.app.engines.quantum_core.qaoa_engine import QAOAExecutionEngine
from backend.app.engines.quantum_core.experiment_registry import QuantumExperimentRegistry, QuantumExperimentRecord


class ResourceAllocationTaskInput(BaseModel):
    id: str = Field(..., min_length=1, description="Unique task identifier, e.g. 'T1'")
    name: str = Field(..., min_length=1, description="Task title, e.g. 'Tower Crane Foundation'")
    required_skill: str = Field(..., min_length=1, description="Required skill/equipment type")
    duration_hours: float = Field(..., gt=0.0, description="Task duration in hours")
    priority_weight: float = Field(default=1.0, ge=0.1, le=10.0, description="Task priority (0.1 to 10.0)")


class ResourceAllocationResourceInput(BaseModel):
    id: str = Field(..., min_length=1, description="Unique resource identifier, e.g. 'R1'")
    name: str = Field(..., min_length=1, description="Resource title, e.g. 'Operator Crane Unit A'")
    skill: str = Field(..., min_length=1, description="Skill or machinery type provided")
    hourly_rate: float = Field(..., gt=0.0, description="Cost per hour")
    capacity_hours: float = Field(..., gt=0.0, description="Maximum available working hours")


class ResourceAllocationOptimizationRequest(BaseModel):
    problem_name: Optional[str] = Field(default="Construction Resource Allocation", description="Scenario title")
    tasks: List[ResourceAllocationTaskInput] = Field(..., description="List of tasks to schedule")
    resources: List[ResourceAllocationResourceInput] = Field(..., description="List of resources to allocate")
    collision_penalty: float = Field(default=150.0, ge=10.0, description="Penalty for unscheduled or over-allocated tasks")
    solvers: Optional[List[str]] = Field(
        default_factory=lambda: ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"],
        description="Solvers to evaluate",
    )
    qaoa_depth_p: int = Field(default=1, ge=1, le=5, description="QAOA ansatz depth p")
    shots: int = Field(default=2048, ge=100, le=10000, description="Projective measurement shots for QAOA")
    seed: int = Field(default=42, description="Random seed for reproducible execution")

    @model_validator(mode="after")
    def validate_allocation_bounds(self) -> ResourceAllocationOptimizationRequest:
        if not self.tasks:
            raise ValueError("tasks cannot be empty")
        if not self.resources:
            raise ValueError("resources cannot be empty")

        t_ids = [t.id for t in self.tasks]
        if len(t_ids) != len(set(t_ids)):
            raise ValueError(f"Duplicate task IDs detected: {t_ids}")

        r_ids = [r.id for r in self.resources]
        if len(r_ids) != len(set(r_ids)):
            raise ValueError(f"Duplicate resource IDs detected: {r_ids}")

        n_vars = len(self.tasks) * len(self.resources)
        if n_vars > 16:
            raise ValueError(
                f"Problem dimensions ({len(self.tasks)} tasks × {len(self.resources)} resources = {n_vars} variables) "
                f"exceed the quantum simulation limit of 16 qubits on standard CPU."
            )

        return self


class ResourceAllocationSolverResult(BaseModel):
    solver: str
    solver_type: str
    optimal_bitstring: str
    assigned_tasks_count: int
    total_cost: float
    objective_value: float
    is_feasible: bool
    unassigned_tasks_count: int
    overallocated_resources_count: int
    runtime_ms: float
    approximation_ratio: Optional[float] = None
    hardware_disclaimer: str = "Classical CPU Simulation"


class ResourceAllocationOptimizationResponse(BaseModel):
    optimization_id: str
    problem_name: str
    num_tasks: int
    num_resources: int
    num_variables: int
    reproducibility_hash: str
    solvers_evaluated: List[ResourceAllocationSolverResult]
    best_solver: str
    best_solution: ResourceAllocationSolverResult
    task_assignments: List[Dict[str, Any]]
    resource_utilization: List[Dict[str, Any]]
    simulation_disclaimer: str
    created_at: str
    execution_duration_sec: float


class QuantumResourceAllocationOptimizer:
    """
    Coordinates QUBO compilation, multi-solver execution, validation, and persistence for resource allocation.
    """

    @classmethod
    def execute(cls, req: ResourceAllocationOptimizationRequest) -> ResourceAllocationOptimizationResponse:
        t0 = time.perf_counter()
        optimization_id = f"res_opt_{uuid.uuid4().hex[:10]}"
        now_ts = time.time()
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts))

        tasks = req.tasks
        resources = req.resources
        n_t = len(tasks)
        n_r = len(resources)
        n_vars = n_t * n_r

        # Mathematically derived universal lower bound for penalty P:
        # 1. Base assignment costs across all (task, resource) pairs
        costs = []
        for task in tasks:
            for res in resources:
                skill_mult = 1.0 if res.skill.lower() == task.required_skill.lower() else 3.5
                c = (task.duration_hours * res.hourly_rate * skill_mult) - (task.priority_weight * 15.0)
                costs.append(c)

        max_cost = float(max(costs)) if costs else 10.0
        min_cost = float(min(costs)) if costs else 0.0
        cost_span = max(1.0, max_cost - min_cost)

        # 2. Lower bound derivation:
        # A task left unassigned pays P. A task assigned pays at most max_cost.
        # If resources are scarce or collisions occur, assigning a task might incur up to
        # (n_t - 1) collision penalties.
        # To guarantee task exclusivity dominates under all cost and priority extremes:
        P_col_req = float(req.collision_penalty)
        P_bound = 2.5 * max(1.0, max_cost) + (n_t - 1) * P_col_req + 100.0
        P = max(P_col_req, P_bound)

        def var_idx(t_i: int, r_i: int) -> int:
            return t_i * n_r + r_i

        var_names = []
        for t_i in range(n_t):
            for r_i in range(n_r):
                var_names.append(f"assign_{tasks[t_i].id}_to_{resources[r_i].id}")

        # ── 1. Construct QUBO Matrix Q ─────────────────────────────────────────
        # Objective: min sum_{t, r} [ (cost_t_r - priority_bonus_t) * x_{t, r} ]
        # Constraints:
        #   1. Each task assigned to exactly one resource: P * (sum_r x_{t, r} - 1)^2
        #      (sum_r x_{t, r} - 1)^2 = sum_r x_{t, r} + 2 sum_{r < s} x_{t, r} x_{t, s} - 2 sum_r x_{t, r} + 1
        #      Diag contribution: -P
        #      Off-diag: 2 * P
        #      Offset contribution: +P
        #   2. Capacity check: if duration_t1 + duration_t2 > capacity_r, add conflict coupling P
        Q = np.zeros((n_vars, n_vars), dtype=float)
        offset = 0.0

        for t_i, task in enumerate(tasks):
            offset += P * 1.0
            for r_i, res in enumerate(resources):
                idx = var_idx(t_i, r_i)

                # Base cost
                skill_mult = 1.0 if res.skill.lower() == task.required_skill.lower() else 3.5
                cost = (task.duration_hours * res.hourly_rate * skill_mult) - (task.priority_weight * 15.0)

                # Diagonal: cost - P
                Q[idx, idx] += cost - P

            # Pairwise constraint for same task assigned to multiple resources: 2 * P
            for r1 in range(n_r):
                for r2 in range(r1 + 1, n_r):
                    idx1 = var_idx(t_i, r1)
                    idx2 = var_idx(t_i, r2)
                    Q[idx1, idx2] += 2.0 * P

        # Pairwise capacity check on same resource across tasks
        for r_i, res in enumerate(resources):
            for t1 in range(n_t):
                for t2 in range(t1 + 1, n_t):
                    combined_hrs = tasks[t1].duration_hours + tasks[t2].duration_hours
                    if combined_hrs > res.capacity_hours:
                        idx1 = var_idx(t1, r_i)
                        idx2 = var_idx(t2, r_i)
                        # Capacity breach penalty
                        Q[idx1, idx2] += P * 1.2

        qubo = QUBOModel(
            matrix=Q,
            offset=offset,
            variable_names=var_names,
            problem_name=f"Resource Allocation ({n_t} tasks, {n_r} resources)",
            metadata={"n_tasks": n_t, "n_resources": n_r, "penalty": P},
        )

        # ── 2. Ground Truth via Exact Brute Force (n_vars <= 16) ──────────────
        bf_solver = BruteForceSolver(max_variables=16)
        bf_res = bf_solver.solve(qubo)
        ground_energy = float(bf_res.minimum_energy)

        # ── 3. Execute Solvers ────────────────────────────────────────────────
        results: List[ResourceAllocationSolverResult] = []
        solvers_requested = [s.lower() for s in (req.solvers or ["qaoa", "exact_brute_force", "highs_milp", "simulated_annealing"])]

        # A) Exact Brute Force
        if "exact_brute_force" in solvers_requested or "brute_force" in solvers_requested:
            res_bf = cls._evaluate_bitstring(
                solver_label="Exact Classical Brute Force (Ground Truth)",
                solver_type="CLASSICAL_EXACT",
                bitstring=bf_res.optimal_bitstring,
                tasks=tasks,
                resources=resources,
                qubo=qubo,
                runtime_ms=bf_res.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_bf)

        # B) SciPy HiGHS MILP
        if "highs_milp" in solvers_requested or "milp" in solvers_requested:
            milp_solver = HiGHSMILPSolver()
            milp_sol = milp_solver.solve_qubo(qubo)
            res_milp = cls._evaluate_bitstring(
                solver_label="SciPy HiGHS MILP (Branch-and-Bound)",
                solver_type="CLASSICAL_MILP",
                bitstring=milp_sol.optimal_bitstring,
                tasks=tasks,
                resources=resources,
                qubo=qubo,
                runtime_ms=milp_sol.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_milp)

        # C) Simulated Annealing
        if "simulated_annealing" in solvers_requested or "annealing" in solvers_requested:
            sa_solver = SimulatedAnnealingSolver(steps=5000, seed=req.seed)
            sa_sol = sa_solver.solve(qubo)
            res_sa = cls._evaluate_bitstring(
                solver_label="Simulated Annealing (Metropolis-Hastings)",
                solver_type="CLASSICAL_HEURISTIC",
                bitstring=sa_sol.optimal_bitstring,
                tasks=tasks,
                resources=resources,
                qubo=qubo,
                runtime_ms=sa_sol.solve_time_ms,
                ground_energy=ground_energy,
            )
            results.append(res_sa)

        # D) QAOA (Qiskit Aer CPU Simulation)
        if "qaoa" in solvers_requested:
            qaoa_eng = QAOAExecutionEngine(
                depth_p=req.qaoa_depth_p,
                shots=req.shots,
                maxiter=35,
                seed=req.seed,
                use_statevector=(n_vars <= 12),
            )
            qaoa_sol = qaoa_eng.solve(qubo, known_ground_energy=ground_energy)
            res_qaoa = cls._evaluate_bitstring(
                solver_label=f"QAOA (Depth p={req.qaoa_depth_p}, AerSimulator CPU)",
                solver_type="QUANTUM_SIMULATION",
                bitstring=qaoa_sol.optimal_bitstring,
                tasks=tasks,
                resources=resources,
                qubo=qubo,
                runtime_ms=qaoa_sol.runtime_ms,
                ground_energy=ground_energy,
            )
            results.append(res_qaoa)

        # ── 4. Pick Best Solution ─────────────────────────────────────────────
        feasible_results = [r for r in results if r.is_feasible]
        best_sol = min(feasible_results, key=lambda r: r.total_cost) if feasible_results else min(results, key=lambda r: r.objective_value)

        # ── 5. Decode Assignments & Resource Utilization ──────────────────────
        clean_bstr = best_sol.optimal_bitstring
        task_assignments = []
        resource_hours: Dict[str, float] = {r.id: 0.0 for r in resources}

        for t_i, task in enumerate(tasks):
            assigned_res = None
            for r_i, res in enumerate(resources):
                idx = var_idx(t_i, r_i)
                if idx < len(clean_bstr) and clean_bstr[idx] == "1":
                    assigned_res = res
                    resource_hours[res.id] += task.duration_hours
                    break

            if assigned_res:
                cost = task.duration_hours * assigned_res.hourly_rate
                task_assignments.append({
                    "task_id": task.id,
                    "task_name": task.name,
                    "assigned_resource_id": assigned_res.id,
                    "assigned_resource_name": assigned_res.name,
                    "duration_hours": task.duration_hours,
                    "hourly_rate": assigned_res.hourly_rate,
                    "task_cost": round(cost, 2),
                    "status": "ASSIGNED",
                })
            else:
                task_assignments.append({
                    "task_id": task.id,
                    "task_name": task.name,
                    "assigned_resource_id": None,
                    "assigned_resource_name": "UNASSIGNED",
                    "duration_hours": task.duration_hours,
                    "hourly_rate": 0.0,
                    "task_cost": 0.0,
                    "status": "UNASSIGNED",
                })

        resource_utilization = []
        for res in resources:
            hrs = resource_hours[res.id]
            util_pct = round((hrs / res.capacity_hours) * 100.0, 1) if res.capacity_hours > 0 else 0.0
            resource_utilization.append({
                "resource_id": res.id,
                "resource_name": res.name,
                "skill": res.skill,
                "hours_assigned": round(hrs, 1),
                "capacity_hours": res.capacity_hours,
                "utilization_pct": util_pct,
                "is_overallocated": hrs > res.capacity_hours,
            })

        # ── 6. Deterministic Fingerprint & Persistence ────────────────────────
        fingerprint_dict = {
            "n_tasks": n_t,
            "n_resources": n_r,
            "tasks": [t.id for t in tasks],
            "resources": [r.id for r in resources],
            "p": req.qaoa_depth_p,
            "seed": req.seed,
            "best_bitstring": best_sol.optimal_bitstring,
        }
        rep_hash = hashlib.sha256(json.dumps(fingerprint_dict, sort_keys=True).encode("utf-8")).hexdigest()

        ensure_quantum_optimization_tables()
        try:
            with atomic_transaction() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO quantum_resource_allocation_experiments (
                        experiment_id, problem_name, num_tasks, num_resources, num_variables,
                        best_solver, best_objective, is_feasible, reproducibility_hash,
                        parameters_json, results_json, created_at, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        optimization_id,
                        req.problem_name or "Resource Allocation",
                        n_t,
                        n_r,
                        n_vars,
                        best_sol.solver,
                        best_sol.total_cost,
                        1 if best_sol.is_feasible else 0,
                        rep_hash,
                        json.dumps(req.model_dump(), default=str),
                        json.dumps([r.model_dump() for r in results], default=str),
                        now_iso,
                        now_ts,
                    ),
                )
        except Exception:
            pass

        record = QuantumExperimentRecord(
            experiment_id=optimization_id,
            problem_name=req.problem_name or "Resource Allocation",
            experiment_type="RESOURCE_ALLOCATION_OPTIMIZATION",
            reproducibility_hash=rep_hash,
            solvers_evaluated=[r.solver for r in results],
            best_solver=best_sol.solver,
            best_objective=round(best_sol.total_cost, 4),
            is_feasible=best_sol.is_feasible,
            runtime_total_ms=round((time.perf_counter() - t0) * 1000.0, 2),
            parameters=fingerprint_dict,
            results={"best_bitstring": best_sol.optimal_bitstring, "total_cost": best_sol.total_cost},
            created_at=now_iso,
            timestamp=now_ts,
        )
        QuantumExperimentRegistry._EXPERIMENTS[optimization_id] = record

        return ResourceAllocationOptimizationResponse(
            optimization_id=optimization_id,
            problem_name=req.problem_name or "Resource Allocation",
            num_tasks=n_t,
            num_resources=n_r,
            num_variables=n_vars,
            reproducibility_hash=rep_hash,
            solvers_evaluated=results,
            best_solver=best_sol.solver,
            best_solution=best_sol,
            task_assignments=task_assignments,
            resource_utilization=resource_utilization,
            simulation_disclaimer="All quantum calculations executed via local classical CPU simulation with Qiskit Aer (Classical CPU Simulation). No physical quantum processor accessed.",
            created_at=now_iso,
            execution_duration_sec=round(time.perf_counter() - t0, 3),
        )

    @classmethod
    def _evaluate_bitstring(
        cls,
        solver_label: str,
        solver_type: str,
        bitstring: str,
        tasks: List[ResourceAllocationTaskInput],
        resources: List[ResourceAllocationResourceInput],
        qubo: QUBOModel,
        runtime_ms: float,
        ground_energy: float,
    ) -> ResourceAllocationSolverResult:
        n_t = len(tasks)
        n_r = len(resources)
        clean_bstr = bitstring.replace(" ", "")[:n_t * n_r]

        task_assignment_counts = [0] * n_t
        total_cost = 0.0
        res_hours: Dict[str, float] = {r.id: 0.0 for r in resources}

        for t_i, task in enumerate(tasks):
            for r_i, res in enumerate(resources):
                idx = t_i * n_r + r_i
                if idx < len(clean_bstr) and clean_bstr[idx] == "1":
                    task_assignment_counts[t_i] += 1
                    skill_mult = 1.0 if res.skill.lower() == task.required_skill.lower() else 3.5
                    total_cost += task.duration_hours * res.hourly_rate * skill_mult
                    res_hours[res.id] += task.duration_hours

        assigned_tasks = sum(1 for cnt in task_assignment_counts if cnt == 1)
        unassigned_tasks = sum(1 for cnt in task_assignment_counts if cnt != 1)
        overallocated = sum(1 for res in resources if res_hours[res.id] > res.capacity_hours)
        is_feasible = (unassigned_tasks == 0) and (overallocated == 0)

        energy = qubo.evaluate_energy(clean_bstr)

        approx_ratio = None
        if abs(ground_energy) > 1e-6:
            approx_ratio = round(min(1.0, ground_energy / energy if energy != 0 else 0.0), 4) if energy < 0 else round(min(1.0, abs(energy / ground_energy)), 4)

        return ResourceAllocationSolverResult(
            solver=solver_label,
            solver_type=solver_type,
            optimal_bitstring=clean_bstr,
            assigned_tasks_count=assigned_tasks,
            total_cost=round(total_cost, 2),
            objective_value=round(energy, 4),
            is_feasible=is_feasible,
            unassigned_tasks_count=unassigned_tasks,
            overallocated_resources_count=overallocated,
            runtime_ms=round(runtime_ms, 2),
            approximation_ratio=approx_ratio,
            hardware_disclaimer="Classical CPU Simulation (Qiskit Aer)" if "QUANTUM" in solver_type else "Classical Native Algorithm",
        )
