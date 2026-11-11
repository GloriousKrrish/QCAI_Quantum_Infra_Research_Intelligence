"""
Phase 07.5 — Construction Cash Flow Scheduling Engine.
Synthesizes time-phased S-curve capital expenditures, contractor mobilization advances,
retention withholdings (5%), and monthly funding requirements based on Phase 07.4 cost estimates.
"""

from __future__ import annotations

import collections
import datetime
import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    ComprehensiveCostEstimateResponse,
    ConstructionCashFlowPlan,
    MonthlyCashFlowItem,
    ScheduleTask,
)

logger = logging.getLogger(__name__)


class ConstructionCashFlowEngine:
    """
    Computes monthly earned value expenditure and net cash-outflow schedules.
    """

    def generate_cashflow_schedule(
        self,
        tasks: List[ScheduleTask],
        cost_estimate: Optional[ComprehensiveCostEstimateResponse] = None,
        total_budget_crore_override: Optional[float] = None,
        mobilization_advance_pct: float = 10.0,
        retention_pct: float = 5.0,
    ) -> ConstructionCashFlowPlan:
        """
        Distributes total construction budget across calendar months following task schedules.
        """
        # Determine total capex
        if total_budget_crore_override and total_budget_crore_override > 0:
            total_budget_cr = float(total_budget_crore_override)
        elif cost_estimate:
            total_budget_cr = float(cost_estimate.total_cost_crore)
        else:
            total_budget_cr = sum(t.cost_allocation_crore for t in tasks) or 50.0

        if not tasks:
            return ConstructionCashFlowPlan(
                scenario_id="unknown",
                total_budget_crore=total_budget_cr,
                monthly_flows=[],
                peak_monthly_funding_crore=0.0,
                peak_month_index=1,
                retention_total_crore=0.0,
                assumptions=["No active tasks provided."],
            )

        # Find project date bounds
        start_dates = [datetime.date.fromisoformat(t.start_date) for t in tasks]
        end_dates = [datetime.date.fromisoformat(t.end_date) for t in tasks]
        min_date = min(start_dates)
        max_date = max(end_dates)

        current_m = datetime.date(min_date.year, min_date.month, 1)
        end_m = datetime.date(max_date.year, max_date.month, 1)

        monthly_raw_expenditure: Dict[str, float] = collections.defaultdict(float)
        monthly_stage_expenditure: Dict[str, Dict[str, float]] = collections.defaultdict(lambda: collections.defaultdict(float))

        # Distribute each task's cost across its overlapping months
        for t in tasks:
            t_s = datetime.date.fromisoformat(t.start_date)
            t_e = datetime.date.fromisoformat(t.end_date)
            t_cost = t.cost_allocation_crore
            t_total_days = max(1, (t_e - t_s).days + 1)

            # Iterate through months overlapping this task
            m_cursor = datetime.date(t_s.year, t_s.month, 1)
            while m_cursor <= t_e:
                m_label = m_cursor.strftime("%Y-%m")
                if m_cursor.month == 12:
                    m_next = datetime.date(m_cursor.year + 1, 1, 1)
                else:
                    m_next = datetime.date(m_cursor.year, m_cursor.month + 1, 1)

                overlap_start = max(t_s, m_cursor)
                overlap_end = min(t_e, m_next - datetime.timedelta(days=1))
                overlap_days = max(0, (overlap_end - overlap_start).days + 1)

                portion = (overlap_days / t_total_days) * t_cost
                monthly_raw_expenditure[m_label] += portion

                stg_name = t.stage.value if hasattr(t.stage, "value") else str(t.stage)
                monthly_stage_expenditure[m_label][stg_name] += round(portion, 3)

                m_cursor = m_next

        # Normalize raw task portions to exactly match total_budget_cr
        raw_sum = sum(monthly_raw_expenditure.values()) or 1.0
        scale_factor = total_budget_cr / raw_sum

        monthly_flows: List[MonthlyCashFlowItem] = []
        cumulative_cr = 0.0
        peak_monthly_cr = 0.0
        peak_m_idx = 1
        m_index = 1

        iter_m = datetime.date(min_date.year, min_date.month, 1)
        while iter_m <= end_m:
            m_label = iter_m.strftime("%Y-%m")
            raw_val = monthly_raw_expenditure.get(m_label, 0.0)
            norm_exp = raw_val * scale_factor

            cumulative_cr += norm_exp
            util_pct = min(100.0, round((cumulative_cr / total_budget_cr) * 100.0, 1))

            # Retention deduction (e.g. 5% withheld from contractor progress billing)
            retention_held = norm_exp * (retention_pct / 100.0)
            net_payment = norm_exp - retention_held

            # Month 1 receives mobilization advance (10%)
            if m_index == 1:
                net_payment += total_budget_cr * (mobilization_advance_pct / 100.0)

            if norm_exp > peak_monthly_cr:
                peak_monthly_cr = norm_exp
                peak_m_idx = m_index

            stg_dict = {
                k: round(v * scale_factor, 3)
                for k, v in monthly_stage_expenditure.get(m_label, {}).items()
            }

            monthly_flows.append(
                MonthlyCashFlowItem(
                    month_index=m_index,
                    year_month=m_label,
                    stage_breakdown=stg_dict,
                    planned_expenditure_crore=round(norm_exp, 3),
                    cumulative_expenditure_crore=round(cumulative_cr, 3),
                    budget_utilization_pct=util_pct,
                    retention_held_crore=round(retention_held, 3),
                    net_payment_milestone_crore=round(net_payment, 3),
                )
            )

            if iter_m.month == 12:
                iter_m = datetime.date(iter_m.year + 1, 1, 1)
            else:
                iter_m = datetime.date(iter_m.year, iter_m.month + 1, 1)
            m_index += 1

        total_retention = sum(item.retention_held_crore for item in monthly_flows)
        mob_adv = round(total_budget_cr * (mobilization_advance_pct / 100.0), 4)
        ret_tot = round(total_budget_cr * (retention_pct / 100.0), 4)

        return ConstructionCashFlowPlan(
            scenario_id=cost_estimate.scenario_id if cost_estimate else "default_scenario",
            total_budget_crore=round(total_budget_cr, 2),
            mobilization_advance_crore=mob_adv,
            monthly_flows=monthly_flows,
            peak_monthly_funding_crore=round(peak_monthly_cr, 2),
            peak_month_index=peak_m_idx,
            retention_total_crore=ret_tot,
            assumptions=[
                f"{mobilization_advance_pct}% Mobilization Advance credited at Month 1.",
                f"{retention_pct}% Contractor Retention held on progress billings until defect liability.",
                "Values represent planned expenditure based on CPM task schedules.",
                "Does not duplicate DCF / IRR financial metrics (provides cash-flow input feed).",
            ],
        )

    def calculate_cashflow(
        self,
        plan: Any,
        total_budget_crore: Optional[float] = None,
    ) -> ConstructionCashFlowPlan:
        """
        Convenience wrapper accepting a project plan or tasks list.
        """
        tasks = getattr(plan, "tasks", plan if isinstance(plan, list) else [])
        return self.generate_cashflow_schedule(
            tasks=tasks,
            total_budget_crore_override=total_budget_crore,
        )


_default_cashflow_engine: Optional[ConstructionCashFlowEngine] = None


def get_construction_cashflow_engine() -> ConstructionCashFlowEngine:
    """Retrieve singleton ConstructionCashFlowEngine."""
    global _default_cashflow_engine
    if _default_cashflow_engine is None:
        _default_cashflow_engine = ConstructionCashFlowEngine()
    return _default_cashflow_engine
