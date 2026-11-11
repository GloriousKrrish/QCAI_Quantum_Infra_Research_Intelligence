"""
Phase 07.3 — Scenario Comparison Engine.
Performs multi-criteria trade-off evaluation and ranking across alternative development scenarios
for an analyzed parcel based on yield, regulatory risk, capital intensity, and execution speed.
"""

from __future__ import annotations

import datetime
import logging
from typing import Any, Dict, List, Optional

from .schemas import (
    DevelopmentScenario,
    ScenarioComparisonReport,
    ScenarioValidationStatus,
)

logger = logging.getLogger(__name__)


class DevelopmentScenarioComparator:
    """
    Evaluates and compares multiple development feasibility scenarios side-by-side.
    """

    def compare_scenarios(
        self,
        parcel_id: str,
        scenarios: List[DevelopmentScenario],
        objective: str = "BALANCED",
    ) -> ScenarioComparisonReport:
        """
        Compare a list of development scenarios and produce a comprehensive ranking report.

        Args:
            parcel_id: Target parcel identifier.
            scenarios: List of DevelopmentScenario objects.
            objective: Optimization goal ('BALANCED' | 'MAX_YIELD' | 'LOW_RISK' | 'FASTEST').

        Returns:
            ScenarioComparisonReport with metrics table, ranked list, and trade-off narrative.
        """
        if not scenarios:
            return ScenarioComparisonReport(
                parcel_id=parcel_id,
                scenarios=[],
                comparison_metrics=[],
                ranked_scenarios=[],
                trade_off_analysis="No scenarios provided for comparison.",
                recommended_scenario_id=None,
                evaluated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            )

        # 1. Build Comparison Matrix Rows
        metrics: List[Dict[str, Any]] = [
            {
                "metric_key": "total_bua_sqft",
                "label": "Total Built-Up Area",
                "unit": "sq.ft",
                "values": {s.scenario_id: round(s.total_bua_sqft, 0) for s in scenarios},
            },
            {
                "metric_key": "achieved_fsi",
                "label": "Achieved FSI",
                "unit": "ratio",
                "values": {s.scenario_id: s.achieved_fsi for s in scenarios},
            },
            {
                "metric_key": "ground_coverage_pct",
                "label": "Ground Coverage",
                "unit": "%",
                "values": {s.scenario_id: s.ground_coverage_pct for s in scenarios},
            },
            {
                "metric_key": "open_space_pct",
                "label": "Ground Open Space",
                "unit": "%",
                "values": {s.scenario_id: s.open_space_pct for s in scenarios},
            },
            {
                "metric_key": "blocks_count",
                "label": "Building Blocks Count",
                "unit": "units",
                "values": {s.scenario_id: len(s.blocks) for s in scenarios},
            },
            {
                "metric_key": "max_floors",
                "label": "Maximum Floor Count",
                "unit": "floors",
                "values": {
                    s.scenario_id: max([b.floor_count for b in s.blocks], default=0)
                    for s in scenarios
                },
            },
            {
                "metric_key": "parking_bays_required",
                "label": "Parking Bays Required",
                "unit": "bays",
                "values": {s.scenario_id: s.parking_bays_required for s in scenarios},
            },
            {
                "metric_key": "estimated_cost_crore",
                "label": "Estimated Construction Capex",
                "unit": "₹ Crore",
                "values": {s.scenario_id: s.estimated_cost_crore for s in scenarios},
            },
            {
                "metric_key": "estimated_duration_months",
                "label": "Execution Duration",
                "unit": "months",
                "values": {s.scenario_id: s.estimated_duration_months for s in scenarios},
            },
            {
                "metric_key": "validation_status",
                "label": "Statutory Validation Status",
                "unit": "tier",
                "values": {s.scenario_id: str(s.validation_status) for s in scenarios},
            },
        ]

        # 2. Compute Multi-Criteria Scoring (0 - 100)
        max_bua = max([s.total_bua_sqft for s in scenarios], default=1.0)
        min_cost = min([s.estimated_cost_crore for s in scenarios], default=1.0)
        min_dur = min([s.estimated_duration_months for s in scenarios], default=1)
        max_open = max([s.open_space_pct for s in scenarios], default=1.0)

        # Objective weight configurations: [yield_wt, risk_wt, cost_wt, open_wt, speed_wt]
        if objective == "MAX_YIELD":
            weights = (0.50, 0.15, 0.10, 0.10, 0.15)
        elif objective == "LOW_RISK":
            weights = (0.15, 0.45, 0.15, 0.15, 0.10)
        elif objective == "FASTEST":
            weights = (0.20, 0.15, 0.15, 0.10, 0.40)
        else:  # BALANCED
            weights = (0.30, 0.25, 0.20, 0.15, 0.10)

        w_yield, w_risk, w_cost, w_open, w_speed = weights

        ranked: List[Dict[str, Any]] = []
        for s in scenarios:
            # Yield score: relative to maximum BUA
            score_yield = (s.total_bua_sqft / max(1.0, max_bua)) * 100.0

            # Risk score: based on statutory compliance status
            if s.validation_status == ScenarioValidationStatus.WITHIN_VERIFIED_LIMITS:
                score_risk = 100.0
            elif s.validation_status == ScenarioValidationStatus.WITHIN_INDICATIVE_LIMITS:
                score_risk = 85.0
            elif s.validation_status == ScenarioValidationStatus.REQUIRES_REGULATORY_REVIEW:
                score_risk = 60.0
            elif s.validation_status == ScenarioValidationStatus.EXCEEDS_DEVELOPMENT_CAPACITY:
                score_risk = 30.0
            else:
                score_risk = 10.0

            # Cost score: lower cost per sqft / capex gets higher score
            score_cost = (min_cost / max(0.1, s.estimated_cost_crore)) * 100.0

            # Open space score: higher green open space
            score_open = (s.open_space_pct / max(1.0, max_open)) * 100.0

            # Speed score: shorter duration
            score_speed = (min_dur / max(1, s.estimated_duration_months)) * 100.0

            composite_score = round(
                w_yield * score_yield
                + w_risk * score_risk
                + w_cost * score_cost
                + w_open * score_open
                + w_speed * score_speed,
                1,
            )

            ranked.append({
                "scenario_id": s.scenario_id,
                "scenario_name": s.scenario_name,
                "typology": str(s.typology),
                "composite_score": composite_score,
                "total_bua_sqft": round(s.total_bua_sqft, 0),
                "achieved_fsi": s.achieved_fsi,
                "estimated_cost_crore": s.estimated_cost_crore,
                "estimated_duration_months": s.estimated_duration_months,
                "validation_status": str(s.validation_status),
                "score_breakdown": {
                    "yield": round(score_yield, 1),
                    "regulatory_trust": round(score_risk, 1),
                    "capital_efficiency": round(score_cost, 1),
                    "open_space": round(score_open, 1),
                    "execution_speed": round(score_speed, 1),
                },
            })

        # Sort descending by composite score
        ranked.sort(key=lambda x: x["composite_score"], reverse=True)
        top_scenario_id = ranked[0]["scenario_id"] if ranked else None

        # 3. Formulate Trade-Off Narrative
        narrative_parts = [
            f"Evaluated {len(scenarios)} candidate development scenarios for parcel '{parcel_id}' under the '{objective}' objective framework.",
        ]
        if ranked:
            top = ranked[0]
            narrative_parts.append(
                f"Top Ranked Option: '{top['scenario_name']}' with a composite score of {top['composite_score']}/100. "
                f"Delivers {top['total_bua_sqft']:,.0f} sq.ft BUA at FSI {top['achieved_fsi']:.2f} with an estimated capex of ₹{top['estimated_cost_crore']} Cr over {top['estimated_duration_months']} months."
            )
            if len(ranked) > 1:
                runner_up = ranked[1]
                narrative_parts.append(
                    f"Alternative Trade-Off: '{runner_up['scenario_name']}' offers score {runner_up['composite_score']}/100. "
                    f"Comparing yields: {top['total_bua_sqft'] - runner_up['total_bua_sqft']:+,.0f} sq.ft delta with ₹{top['estimated_cost_crore'] - runner_up['estimated_cost_crore']:+.2f} Cr capital delta."
                )

        trade_off_analysis = "\n\n".join(narrative_parts)

        return ScenarioComparisonReport(
            parcel_id=parcel_id,
            scenarios=scenarios,
            comparison_metrics=metrics,
            ranked_scenarios=ranked,
            trade_off_analysis=trade_off_analysis,
            recommended_scenario_id=top_scenario_id,
            evaluated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        )


# Global singleton
_scenario_comparator: Optional[DevelopmentScenarioComparator] = None


def get_scenario_comparator() -> DevelopmentScenarioComparator:
    """Obtain or initialize the singleton DevelopmentScenarioComparator."""
    global _scenario_comparator
    if _scenario_comparator is None:
        _scenario_comparator = DevelopmentScenarioComparator()
    return _scenario_comparator

