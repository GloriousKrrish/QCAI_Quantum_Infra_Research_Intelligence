"""
Phase 07.5 — Critical Path Method (CPM) Engine.
Implements rigorous DAG validation, cycle detection, forward pass (ES, EF),
backward pass (LS, LF), Total Float, Free Float, and critical path identification.
"""

from __future__ import annotations

import collections
import logging
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


class CPMValidationError(ValueError):
    """Exception raised when a task dependency graph violates DAG properties."""
    pass


class CriticalPathEngine:
    """
    Standard deterministic Critical Path Method (CPM) calculation engine.
    Calculates Earliest Start/Finish, Latest Start/Finish, Total Float, Free Float,
    and identifies critical paths across validated acyclic task graphs.
    """

    def validate_dependency_graph(
        self,
        tasks: Dict[str, Dict[str, Any]],
    ) -> List[str]:
        """
        Validates task graph structure:
        1. Checks all predecessor task IDs exist in graph.
        2. Checks all durations are strictly positive integers.
        3. Detects circular dependencies via Kahn's topological sort.
        Returns: Topologically sorted list of task IDs.
        """
        if not tasks:
            raise CPMValidationError("Task dependency graph is empty.")

        in_degree: Dict[str, int] = {tid: 0 for tid in tasks}
        adjacency: Dict[str, List[str]] = {tid: [] for tid in tasks}

        for tid, task in tasks.items():
            duration = task.get("duration_days") or task.get("duration_working_days", 0)
            if duration <= 0:
                raise CPMValidationError(
                    f"Task '{tid}' has invalid duration {duration}. Duration must be >= 1."
                )

            deps = task.get("dependencies") or task.get("predecessor_ids", [])
            for pred_id in deps:
                if pred_id not in tasks:
                    raise CPMValidationError(
                        f"Task '{tid}' references missing predecessor dependency '{pred_id}'."
                    )
                adjacency[pred_id].append(tid)
                in_degree[tid] += 1

        # Kahn's algorithm for topological sorting
        queue = collections.deque([tid for tid, deg in in_degree.items() if deg == 0])
        topo_order: List[str] = []

        while queue:
            node = queue.popleft()
            topo_order.append(node)
            for neighbor in adjacency[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(topo_order) != len(tasks):
            # Graph has at least one cycle
            unresolved = [tid for tid, deg in in_degree.items() if deg > 0]
            raise CPMValidationError(
                f"Circular dependency cycle detected among tasks: {unresolved}"
            )

        return topo_order

    def calculate_cpm(
        self,
        tasks: Dict[str, Dict[str, Any]],
    ) -> Tuple[Dict[str, Dict[str, Any]], int, List[str]]:
        """
        Executes full Critical Path Method:
        - Forward pass: ES, EF
        - Backward pass: LS, LF
        - Float calculations: Total Float, Free Float
        - Critical path extraction
        Returns:
            (updated_tasks_dict, total_duration_days, critical_path_task_ids)
        """
        # 1. Topological sort and DAG validation
        topo_order = self.validate_dependency_graph(tasks)

        # Build forward and backward adjacency
        predecessors: Dict[str, List[str]] = {
            tid: tasks[tid].get("dependencies") or tasks[tid].get("predecessor_ids", [])
            for tid in tasks
        }
        successors: Dict[str, List[str]] = {tid: [] for tid in tasks}
        for tid, preds in predecessors.items():
            for p in preds:
                successors[p].append(tid)

        es: Dict[str, int] = {}
        ef: Dict[str, int] = {}

        # 2. Forward Pass: Earliest Start (ES) and Earliest Finish (EF)
        for tid in topo_order:
            preds = predecessors[tid]
            dur = tasks[tid].get("duration_days") or tasks[tid].get("duration_working_days", 1)
            if not preds:
                es[tid] = 0
            else:
                es[tid] = max(ef[p] for p in preds)
            ef[tid] = es[tid] + dur

        # Total project makespan in working days
        total_duration = max(ef.values()) if ef else 0

        # 3. Backward Pass: Latest Start (LS) and Latest Finish (LF)
        ls: Dict[str, int] = {}
        lf: Dict[str, int] = {}

        for tid in reversed(topo_order):
            succs = successors[tid]
            dur = tasks[tid].get("duration_days") or tasks[tid].get("duration_working_days", 1)
            if not succs:
                lf[tid] = total_duration
            else:
                lf[tid] = min(ls[s] for s in succs)
            ls[tid] = lf[tid] - dur

        # 4. Total Float, Free Float, and Critical Status
        total_float: Dict[str, int] = {}
        free_float: Dict[str, int] = {}
        critical_tasks: Set[str] = set()

        for tid in topo_order:
            tf = ls[tid] - es[tid]
            total_float[tid] = max(0, tf)

            succs = successors[tid]
            if not succs:
                ff = total_duration - ef[tid]
            else:
                ff = min(es[s] for s in succs) - ef[tid]
            free_float[tid] = max(0, ff)

            if total_float[tid] == 0:
                critical_tasks.add(tid)

        # 5. Extract contiguous Critical Path sequence
        critical_path: List[str] = []
        for tid in topo_order:
            if tid in critical_tasks:
                critical_path.append(tid)

        # 6. Mutate / update task dictionary with computed values
        updated_tasks = {}
        for tid, t in tasks.items():
            updated = dict(t)
            updated["early_start_day"] = es[tid]
            updated["early_finish_day"] = ef[tid]
            updated["late_start_day"] = ls[tid]
            updated["late_finish_day"] = lf[tid]
            updated["total_float_days"] = total_float[tid]
            updated["free_float_days"] = free_float[tid]
            updated["is_critical"] = (tid in critical_tasks)
            updated_tasks[tid] = updated

        return updated_tasks, total_duration, critical_path

    def solve_cpm(
        self,
        tasks: Any,
    ) -> Tuple[List[Any], List[str], int]:
        """
        Calculates CPM for ScheduleTask objects or raw task dictionaries.
        Returns: (solved_tasks, critical_path, total_duration)
        """
        tasks_dict = {}
        original_objs = {}
        for t in tasks:
            if hasattr(t, "task_id"):
                tid = t.task_id
                dur = getattr(t, "duration_days", None) or getattr(t, "duration_working_days", 1)
                deps = getattr(t, "dependencies", None) or getattr(t, "predecessor_ids", [])
                original_objs[tid] = t
            elif isinstance(t, dict):
                tid = t.get("task_id", "")
                dur = t.get("duration_days") or t.get("duration_working_days", 1)
                deps = t.get("dependencies") or t.get("predecessor_ids", [])
                original_objs[tid] = t
            else:
                continue

            tasks_dict[tid] = {
                "task_id": tid,
                "duration_days": dur,
                "dependencies": deps,
            }

        updated_dict, total_dur, crit_path = self.calculate_cpm(tasks_dict)
        solved_tasks = []
        for tid, orig in original_objs.items():
            info = updated_dict.get(tid, {})
            if hasattr(orig, "model_copy"):
                t_solved = orig.model_copy(update={
                    "early_start_day": info.get("early_start_day", 0),
                    "early_finish_day": info.get("early_finish_day", 0),
                    "late_start_day": info.get("late_start_day", 0),
                    "late_finish_day": info.get("late_finish_day", 0),
                    "total_float_days": info.get("total_float_days", 0),
                    "free_float_days": info.get("free_float_days", 0),
                    "is_critical": info.get("is_critical", False),
                })
                solved_tasks.append(t_solved)
            elif isinstance(orig, dict):
                merged = dict(orig)
                merged.update(info)
                solved_tasks.append(merged)
            else:
                solved_tasks.append(orig)

        return solved_tasks, crit_path, total_dur


_default_cpm_engine: Optional[CriticalPathEngine] = None


def get_critical_path_engine() -> CriticalPathEngine:
    """Retrieve singleton CriticalPathEngine."""
    global _default_cpm_engine
    if _default_cpm_engine is None:
        _default_cpm_engine = CriticalPathEngine()
    return _default_cpm_engine
