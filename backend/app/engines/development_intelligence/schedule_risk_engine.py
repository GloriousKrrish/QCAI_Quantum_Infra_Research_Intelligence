"""
Phase 07.5 — Schedule Risk & Monte Carlo Delay Simulation Engine.
Simulates schedule uncertainty under weather disruptions, procurement lead-time volatility,
and approval variations via reproducible Monte Carlo sampling, computing P50, P80, and P90 completion targets.
"""

from __future__ import annotations

import collections
import datetime
import logging
import math
import random
from typing import Any, Dict, List, Optional, Tuple

from .critical_path_engine import CriticalPathEngine, get_critical_path_engine
from .project_calendar import ProjectCalendarEngine, get_project_calendar_engine
from .schemas import (
    MonteCarloDelaySimulationResult,
    ScheduleTask,
)

logger = logging.getLogger(__name__)


class ScheduleRiskSimulationEngine:
    """
    Executes Monte Carlo schedule simulations on validated CPM task networks.
    """

    def __init__(
        self,
        cpm_engine: Optional[CriticalPathEngine] = None,
        calendar_engine: Optional[ProjectCalendarEngine] = None,
    ) -> None:
        self.cpm_engine = cpm_engine or get_critical_path_engine()
        self.calendar_engine = calendar_engine or get_project_calendar_engine()

    def simulate_delays(
        self,
        tasks: List[ScheduleTask],
        base_start_date_str: str,
        simulation_runs: int = 500,
        random_seed: int = 42,
        target_completion_date_str: Optional[str] = None,
    ) -> MonteCarloDelaySimulationResult:
        """
        Executes stochastic Monte Carlo CPM iterations across task networks.
        """
        if not tasks:
            raise ValueError("No tasks provided for Monte Carlo delay simulation.")

        # Set reproducible pseudo-random seed
        rng = random.Random(random_seed)

        # Baseline deterministic task dict
        task_dict: Dict[str, Dict[str, Any]] = {
            t.task_id: {
                "task_id": t.task_id,
                "duration_days": t.duration_days,
                "dependencies": list(t.dependencies),
                "stage": t.stage,
            }
            for t in tasks
        }

        # Deterministic CPM solve
        _, det_duration_days, _ = self.cpm_engine.calculate_cpm(task_dict)

        base_start = datetime.date.fromisoformat(base_start_date_str)
        cal = self.calendar_engine
        det_comp_date = cal.add_working_days(base_start, det_duration_days).isoformat()

        simulated_durations: List[int] = []
        task_delays_sum: Dict[str, float] = collections.defaultdict(float)

        # Monte Carlo Iteration Loop
        for _ in range(simulation_runs):
            sampled_tasks: Dict[str, Dict[str, Any]] = {}
            for tid, t in task_dict.items():
                d_base = t["duration_days"]
                stg = str(t["stage"])

                # Uncertainty variance bounds:
                # Approvals, excavation, and external infrastructure have higher variance
                if "APPROVALS" in stg or "EXCAVATION" in stg or "INFRASTRUCTURE" in stg:
                    # Triangular: Min 0.95x, Mode 1.05x, Max 1.55x
                    low = d_base * 0.95
                    mode = d_base * 1.05
                    high = d_base * 1.55
                elif "STRUCTURAL" in stg:
                    # Structural frame: Min 0.95x, Mode 1.0x, Max 1.30x
                    low = d_base * 0.95
                    mode = d_base * 1.00
                    high = d_base * 1.30
                else:
                    # Interior finishing, procurement, design: Min 0.90x, Mode 1.0x, Max 1.25x
                    low = d_base * 0.90
                    mode = d_base * 1.00
                    high = d_base * 1.25

                sampled_dur = max(1, int(round(rng.triangular(low, high, mode))))
                sampled_tasks[tid] = {
                    "task_id": tid,
                    "duration_days": sampled_dur,
                    "dependencies": t["dependencies"],
                }
                task_delays_sum[tid] += (sampled_dur - d_base)

            # Solve CPM for this stochastic realization
            _, sim_dur, _ = self.cpm_engine.calculate_cpm(sampled_tasks)
            simulated_durations.append(sim_dur)

        simulated_durations.sort()

        # Compute Quantiles
        mean_dur = float(sum(simulated_durations) / len(simulated_durations))
        p50_idx = int(0.50 * (len(simulated_durations) - 1))
        p80_idx = int(0.80 * (len(simulated_durations) - 1))
        p90_idx = int(0.90 * (len(simulated_durations) - 1))

        p50_dur = simulated_durations[p50_idx]
        p80_dur = simulated_durations[p80_idx]
        p90_dur = simulated_durations[p90_idx]

        p50_date = cal.add_working_days(base_start, p50_dur).isoformat()
        p80_date = cal.add_working_days(base_start, p80_dur).isoformat()
        p90_date = cal.add_working_days(base_start, p90_dur).isoformat()

        # Probability of meeting user's target completion date
        target_prob = 100.0
        if target_completion_date_str:
            try:
                target_date = datetime.date.fromisoformat(target_completion_date_str)
                target_avail_working_days = cal.calculate_working_days_between(base_start, target_date)
                successful_runs = sum(1 for d in simulated_durations if d <= target_avail_working_days)
                target_prob = round((successful_runs / simulation_runs) * 100.0, 1)
            except Exception as e:
                logger.warning(f"Error evaluating target date probability: {e}")

        # Top contributors to schedule uncertainty
        top_contributors = []
        for tid, d_sum in sorted(task_delays_sum.items(), key=lambda x: x[1], reverse=True)[:5]:
            orig = next((t for t in tasks if t.task_id == tid), None)
            name = orig.task_name if orig else tid
            avg_delay = round(d_sum / simulation_runs, 1)
            top_contributors.append({
                "task_id": tid,
                "task_name": name,
                "average_simulated_delay_days": avg_delay,
                "delay_sensitivity_index": round(avg_delay / (orig.duration_days if orig else 1), 2),
            })

        # Downsample distribution for visualization (e.g. 50 bins/samples)
        step = max(1, len(simulated_durations) // 50)
        samples = simulated_durations[::step]

        # Calculate histogram bins
        min_d = min(simulated_durations) if simulated_durations else 0
        max_d = max(simulated_durations) if simulated_durations else 0
        num_bins = 10
        bin_width = max(1, math.ceil((max_d - min_d + 1) / num_bins))
        bins = []
        for b in range(num_bins):
            b_start = min_d + b * bin_width
            b_end = b_start + bin_width - 1
            count = sum(1 for d in simulated_durations if b_start <= d <= b_end)
            pct = round((count / simulation_runs) * 100.0, 1)
            bins.append({
                "bin_index": b,
                "range_start": b_start,
                "range_end": b_end,
                "count": count,
                "percentage": pct,
            })

        return MonteCarloDelaySimulationResult(
            simulation_runs=simulation_runs,
            random_seed=random_seed,
            deterministic_duration_days=det_duration_days,
            deterministic_completion_date=det_comp_date,
            mean_duration_days=round(mean_dur, 1),
            median_duration_days=float(p50_dur),
            p50_completion_date=p50_date,
            p80_duration_days=p80_dur,
            p80_completion_date=p80_date,
            p90_duration_days=p90_dur,
            p90_completion_date=p90_date,
            target_date_probability_pct=target_prob,
            duration_distribution_samples=samples,
            histogram_bins=bins,
            top_uncertainty_contributors=top_contributors,
            risk_simulation_notes=(
                f"Monte Carlo analysis executed with {simulation_runs} iterations (seed {random_seed}). "
                "Models PERT/triangular distributions across weather dampening, approval variability, and supply lead-times. "
                "Explicitly an illustrative planning forecast, not guaranteed historical statistics."
            ),
        )

    def run_simulation(
        self,
        plan: Any,
        request: Optional[Any] = None,
    ) -> MonteCarloDelaySimulationResult:
        """
        Convenience wrapper accepting a project plan or tasks list.
        """
        tasks = getattr(plan, "tasks", plan if isinstance(plan, list) else [])
        start_date = getattr(plan, "start_date", "2026-06-01")
        runs = getattr(request, "simulation_runs", 500) if request else 500
        seed = getattr(request, "random_seed", 42) if request else 42
        target = getattr(request, "target_completion_date", None) if request else None

        return self.simulate_delays(
            tasks=tasks,
            base_start_date_str=start_date,
            simulation_runs=runs,
            random_seed=seed,
            target_completion_date_str=target,
        )


_default_schedule_risk_engine: Optional[ScheduleRiskSimulationEngine] = None


def get_schedule_risk_engine() -> ScheduleRiskSimulationEngine:
    """Retrieve singleton ScheduleRiskSimulationEngine."""
    global _default_schedule_risk_engine
    if _default_schedule_risk_engine is None:
        _default_schedule_risk_engine = ScheduleRiskSimulationEngine()
    return _default_schedule_risk_engine
