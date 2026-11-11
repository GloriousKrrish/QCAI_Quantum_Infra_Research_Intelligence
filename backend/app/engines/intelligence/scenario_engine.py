"""
scenario_engine.py - Cross-Parcel Multi-Scenario Feasibility & Pareto Frontier Engine.

Phase 05.8 Intelligence Integration Layer:
Evaluates investment scenarios across multiple parcels, identifies Pareto-efficient
assets across the risk-return spectrum, and summarizes trade-offs.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any, Union

from .financial_pipeline import FinancialIntelligencePipeline
from .suitability_pipeline import SuitabilityIntelligencePipeline
from .risk_pipeline import RiskIntelligencePipeline
from .data_normalizer import IntelligenceDataNormalizer
from .schemas import (
    ScenarioComparisonRequest,
    ScenarioComparisonResponse,
    NormalizedParcelData,
)


class ScenarioIntelligenceEngine:
    """
    Evaluates cross-parcel multi-scenario tradeoffs and computes the Pareto-optimal investment frontier.
    """

    @classmethod
    def compare_scenarios(
        cls,
        request: ScenarioComparisonRequest,
        parcels_data: Optional[List[Dict[str, Any]]] = None,
    ) -> ScenarioComparisonResponse:
        """
        Executes financial and risk scenarios across all target parcels and extracts the Pareto frontier.
        """
        # If no explicit raw parcels passed, synthesize standard benchmark parcels matching requested IDs
        if not parcels_data:
            from .optimization_integration import DEFAULT_CANDIDATE_PARCELS
            parcels_map = {p["id"]: p for p in DEFAULT_CANDIDATE_PARCELS}
            targets = []
            for pid in request.parcel_ids:
                if pid in parcels_map:
                    targets.append(parcels_map[pid])
                else:
                    targets.append({
                        "id": pid,
                        "name": f"Parcel {pid}",
                        "cost_cr": 18.0,
                        "expected_roi_pct": 20.0,
                        "risk_score": 0.25,
                        "area_acres": 6.0,
                        "price_crore": 18.0,
                        "latitude": 18.55,
                        "longitude": 73.80,
                    })
        else:
            targets = parcels_data

        comparison_table: List[Dict[str, Any]] = []

        for p_dict in targets:
            norm_p = IntelligenceDataNormalizer.normalize_parcel(p_dict)
            fin = FinancialIntelligencePipeline.evaluate(norm_p, budget_cr=request.budget_cr)
            risk = RiskIntelligencePipeline.evaluate(norm_p)
            suit = SuitabilityIntelligencePipeline.evaluate(norm_p)

            # Map requested scenarios
            scenario_map = {s.scenario_name.lower(): s for s in fin.scenarios}
            cons = scenario_map.get("conservative")
            bal = scenario_map.get("balanced baseline") or fin.scenarios[0]
            agg = scenario_map.get("aggressive / upside")

            comparison_table.append({
                "parcel_id": norm_p.parcel_id,
                "name": norm_p.name,
                "area_acres": norm_p.area_acres,
                "cost_cr": norm_p.price_crore,
                "suitability_score": suit.composite_suitability_score,
                "suitability_grade": suit.grade,
                "risk_score": risk.composite_risk_score,
                "risk_level": risk.overall_risk_level,
                "conservative_roi_pct": cons.roi_pct if cons else round(fin.baseline_roi_pct * 0.75, 1),
                "balanced_roi_pct": bal.roi_pct,
                "aggressive_roi_pct": agg.roi_pct if agg else round(fin.baseline_roi_pct * 1.35, 1),
                "break_even_years": bal.break_even_years,
                "is_viable": bal.is_viable,
            })

        # Calculate Pareto-efficient parcels (Maximize Balanced ROI, Minimize Risk Score)
        pareto_ids: List[str] = []
        for i, p1 in enumerate(comparison_table):
            dominated = False
            for j, p2 in enumerate(comparison_table):
                if i == j:
                    continue
                # p2 dominates p1 if p2 has >= ROI and <= risk, with at least one strictly better
                if (p2["balanced_roi_pct"] >= p1["balanced_roi_pct"] and p2["risk_score"] <= p1["risk_score"]) and (
                    p2["balanced_roi_pct"] > p1["balanced_roi_pct"] or p2["risk_score"] < p1["risk_score"]
                ):
                    dominated = True
                    break
            if not dominated:
                pareto_ids.append(p1["parcel_id"])

        summary = (
            f"Evaluated {len(comparison_table)} parcels across {len(request.scenarios)} scenario dimensions. "
            f"Identified {len(pareto_ids)} Pareto-efficient assets ({', '.join(pareto_ids)}) "
            f"forming the empirical risk-return investment frontier."
        )

        return ScenarioComparisonResponse(
            comparison_table=comparison_table,
            pareto_efficient_parcels=pareto_ids,
            tradeoff_summary=summary,
        )

