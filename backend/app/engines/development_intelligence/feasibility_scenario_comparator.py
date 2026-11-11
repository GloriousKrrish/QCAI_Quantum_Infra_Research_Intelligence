"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Feasibility Scenario Comparator & Pareto Frontier Engine
Computes multi-objective trade-offs (Financial Return vs Capex vs Carbon vs Duration vs Sustainability).
Identifies non-dominated Pareto-efficient development strategies.
"""

from typing import List, Dict, Any, Optional
from .schemas import (
    UnifiedFeasibilityAssessment,
    ParetoTradeoffItem,
    ParetoComparisonReport
)


class FeasibilityScenarioComparator:
    """
    Evaluates multi-scenario feasibility trade-offs and extracts the non-dominated Pareto frontier.
    """

    def compute_pareto_frontier(
        self,
        assessments: List[UnifiedFeasibilityAssessment]
    ) -> ParetoComparisonReport:
        """
        Analyzes a set of scenario assessments across 5 core objectives:
        - Maximize IRR (%)
        - Maximize Sustainability Score (0-100)
        - Minimize Capex (Crore)
        - Minimize Duration (Working Days)
        - Minimize Carbon Intensity (kg CO2e/sqm)
        """
        if not assessments:
            return ParetoComparisonReport(
                scenarios_evaluated=0,
                pareto_efficient_count=0,
                efficient_scenario_ids=[],
                tradeoff_items=[],
                tradeoff_insights=["No scenarios provided for Pareto analysis."]
            )

        items: List[Dict[str, Any]] = []
        for a in assessments:
            irr = a.financial_summary.get("projected_irr_pct", 18.0)
            capex = a.cost_summary.get("total_cost_crore", 25.0)
            duration = a.schedule_summary.get("total_duration_working_days", 450)
            sust_score = a.sustainability_profile.composite_sustainability_score
            carbon_intensity = a.environmental_impact.carbon_intensity_kg_co2e_per_sqm_bua

            items.append({
                "scenario_id": a.scenario_id,
                "scenario_name": f"{a.typology.value} ({a.scenario_id})",
                "irr": irr,
                "capex": capex,
                "duration": duration,
                "sustainability_score": sust_score,
                "carbon_intensity": carbon_intensity,
                "is_fatal_blocked": a.has_fatal_blockers,
                "dominated_by": []
            })

        # Multi-objective Pareto Dominance Check
        # A dominates B if:
        # A.irr >= B.irr AND A.sust >= B.sust AND A.capex <= B.capex AND A.duration <= B.duration AND A.carbon <= B.carbon
        # with at least one strict inequality.
        # Fatal blocked scenarios are automatically dominated by non-blocked ones.
        for i, a in enumerate(items):
            for j, b in enumerate(items):
                if i == j:
                    continue

                # If B is fatal blocked and A is not, A dominates B
                if not a["is_fatal_blocked"] and b["is_fatal_blocked"]:
                    b["dominated_by"].append(a["scenario_id"])
                    continue
                elif a["is_fatal_blocked"] and not b["is_fatal_blocked"]:
                    continue

                better_or_equal = (
                    a["irr"] >= b["irr"] and
                    a["sustainability_score"] >= b["sustainability_score"] and
                    a["capex"] <= b["capex"] and
                    a["duration"] <= b["duration"] and
                    a["carbon_intensity"] <= b["carbon_intensity"]
                )

                strictly_better = (
                    a["irr"] > b["irr"] or
                    a["sustainability_score"] > b["sustainability_score"] or
                    a["capex"] < b["capex"] or
                    a["duration"] < b["duration"] or
                    a["carbon_intensity"] < b["carbon_intensity"]
                )

                if better_or_equal and strictly_better:
                    b["dominated_by"].append(a["scenario_id"])

        tradeoff_items: List[ParetoTradeoffItem] = []
        efficient_ids: List[str] = []

        for item in items:
            dominated_by = list(set(item["dominated_by"]))
            is_efficient = (len(dominated_by) == 0) and (not item["is_fatal_blocked"])

            if is_efficient:
                efficient_ids.append(item["scenario_id"])
                summary = f"Pareto Efficient: Non-dominated multi-objective frontier with {item['irr']:.1f}% IRR and {item['sustainability_score']:.1f} Sustainability Score."
            else:
                summary = f"Dominated: Inferior trade-off compared to {', '.join(dominated_by[:2])}."

            tradeoff_items.append(
                ParetoTradeoffItem(
                    scenario_id=item["scenario_id"],
                    scenario_name=item["scenario_name"],
                    total_investment_crore=round(item["capex"], 2),
                    projected_irr_pct=round(item["irr"], 2),
                    duration_working_days=int(item["duration"]),
                    sustainability_score=round(item["sustainability_score"], 1),
                    carbon_intensity_kg_sqm=round(item["carbon_intensity"], 1),
                    is_pareto_efficient=is_efficient,
                    dominated_by_scenarios=dominated_by,
                    tradeoff_summary=summary
                )
            )

        # Strategic insights synthesis
        insights: List[str] = []
        insights.append(f"Identified {len(efficient_ids)} Pareto-efficient non-dominated strategies out of {len(assessments)} evaluated.")
        if efficient_ids:
            insights.append(f"Optimal strategic frontier includes scenario(s): {', '.join(efficient_ids)}.")
        else:
            insights.append("No non-dominated scenario found without fatal constraints. Check regulatory road width or zoning restrictions.")

        return ParetoComparisonReport(
            scenarios_evaluated=len(assessments),
            pareto_efficient_count=len(efficient_ids),
            efficient_scenario_ids=efficient_ids,
            tradeoff_items=tradeoff_items,
            tradeoff_insights=insights
        )


_feasibility_scenario_comparator_instance: Optional[FeasibilityScenarioComparator] = None

def get_feasibility_scenario_comparator() -> FeasibilityScenarioComparator:
    global _feasibility_scenario_comparator_instance
    if _feasibility_scenario_comparator_instance is None:
        _feasibility_scenario_comparator_instance = FeasibilityScenarioComparator()
    return _feasibility_scenario_comparator_instance

