"""
financial_pipeline.py - Multi-Scenario Financial Feasibility & Sensitivity Engine.

Phase 05.8 Intelligence Integration Layer:
Generates multi-tier financial scenarios (Conservative, Balanced, Aggressive,
Infrastructure-Led, Budget-Constrained, Custom), evaluates break-even periods,
and conducts multi-parameter sensitivity analysis.
"""

from __future__ import annotations
import math
from typing import Dict, List, Optional, Any, Union

from backend.app.engines.real_estate.development_feasibility import SQFT_PER_ACRE, TYPOLOGY_BENCHMARKS
from .config import ScenarioTemplateType, ScenarioConfig
from .schemas import (
    NormalizedParcelData,
    FinancialScenarioRecord,
    FinancialScenarioResponse,
)


class FinancialIntelligencePipeline:
    """
    Evaluates real estate investment feasibility across multiple financial scenarios
    and stress-tests financial viability under variable market conditions.
    """

    @classmethod
    def evaluate(
        cls,
        parcel: Union[NormalizedParcelData, Dict[str, Any]],
        budget_cr: float = 40.0,
        custom_config: Optional[ScenarioConfig] = None,
    ) -> FinancialScenarioResponse:
        """
        Calculates 5-tier financial scenarios + sensitivity analysis for the target parcel.
        """
        if isinstance(parcel, NormalizedParcelData):
            parcel_id = parcel.parcel_id
            area_acres = parcel.area_acres
            acquisition_cost_cr = parcel.price_crore
            zone_type = parcel.zone_type
        else:
            parcel_id = str(parcel.get("id") or parcel.get("parcel_id") or "UNKNOWN")
            area_acres = float(parcel.get("area_acres") or parcel.get("area") or 5.0)
            acquisition_cost_cr = float(parcel.get("price_crore") or parcel.get("cost_cr") or 20.0)
            zone_type = str(parcel.get("zone_type") or "residential").lower()

        # Fallback to residential benchmark defaults if zone unknown
        benchmark = TYPOLOGY_BENCHMARKS.get(zone_type) or TYPOLOGY_BENCHMARKS["residential"]
        base_fsi = float(benchmark["fsi"])
        base_const_cost_sqft = float(benchmark["construction_cost_sqft"])
        base_sale_price_sqft = float(benchmark["selling_price_sqft"])
        base_duration_months = int(benchmark.get("duration_months", 28))

        builtup_sqft = area_acres * SQFT_PER_ACRE * base_fsi

        # ── 1. Scenarios Configuration ──
        scenarios_data = [
            {
                "name": "Conservative",
                "template": ScenarioTemplateType.CONSERVATIVE,
                "fsi": base_fsi,
                "const_cost_sqft": base_const_cost_sqft * 1.15,
                "sale_price_sqft": base_sale_price_sqft * 0.88,
                "duration_months": int(base_duration_months * 1.25),
                "desc": "Escalated building costs (+15%), discounted absorption (-12%), extended phasing.",
            },
            {
                "name": "Balanced Baseline",
                "template": ScenarioTemplateType.BALANCED,
                "fsi": base_fsi,
                "const_cost_sqft": base_const_cost_sqft,
                "sale_price_sqft": base_sale_price_sqft,
                "duration_months": base_duration_months,
                "desc": "Standard PMRDA empirical market averages for construction and realization.",
            },
            {
                "name": "Aggressive / Upside",
                "template": ScenarioTemplateType.AGGRESSIVE,
                "fsi": round(base_fsi * 1.15, 2),
                "const_cost_sqft": base_const_cost_sqft * 0.95,
                "sale_price_sqft": base_sale_price_sqft * 1.12,
                "duration_months": int(base_duration_months * 0.85),
                "desc": "TDR premium FSI (+15%), value engineering, 12% pricing premium on fast absorption.",
            },
            {
                "name": "Infrastructure-Led",
                "template": ScenarioTemplateType.INFRASTRUCTURE_LED,
                "fsi": round(base_fsi * 1.25, 2),
                "const_cost_sqft": base_const_cost_sqft * 1.05,
                "sale_price_sqft": base_sale_price_sqft * 1.18,
                "duration_months": base_duration_months,
                "desc": "TOD (Transit Oriented Development) corridor incentive with higher FSI & pricing power.",
            },
            {
                "name": "Budget-Constrained",
                "template": ScenarioTemplateType.BUDGET_CONSTRAINED,
                "fsi": base_fsi,
                "const_cost_sqft": base_const_cost_sqft * 0.92,
                "sale_price_sqft": base_sale_price_sqft * 0.95,
                "duration_months": base_duration_months,
                "desc": "Phased capex aligned to available acquisition and development capital limits.",
            },
        ]

        if custom_config:
            scenarios_data.append({
                "name": custom_config.name,
                "template": custom_config.template_type,
                "fsi": custom_config.target_fsi,
                "const_cost_sqft": custom_config.construction_cost_sqft,
                "sale_price_sqft": custom_config.projected_selling_price_sqft,
                "duration_months": custom_config.development_duration_months,
                "desc": f"Custom user assumptions: FSI {custom_config.target_fsi}, const {custom_config.construction_cost_sqft}/sqft.",
            })

        scenario_records: List[FinancialScenarioRecord] = []
        baseline_roi = 0.0

        for sc in scenarios_data:
            fsi = sc["fsi"]
            curr_sqft = area_acres * SQFT_PER_ACRE * fsi
            const_cost_cr = round((curr_sqft * sc["const_cost_sqft"]) / 1e7, 3)
            # Ancillary costs (approvals 6%, infra 8%, contingency 5% = 19%)
            ancillary_cost_cr = round(const_cost_cr * 0.19, 3)
            total_project_cost_cr = round(acquisition_cost_cr + const_cost_cr + ancillary_cost_cr, 3)
            
            projected_revenue_cr = round((curr_sqft * sc["sale_price_sqft"]) / 1e7, 3)
            net_profit_cr = round(projected_revenue_cr - total_project_cost_cr, 3)
            roi_pct = round((net_profit_cr / max(0.01, total_project_cost_cr)) * 100.0, 2)

            # Estimated break-even duration in years
            annual_net_cash_flow = max(0.01, projected_revenue_cr / max(1.0, (sc["duration_months"] / 12.0)))
            break_even_years = round(min(15.0, total_project_cost_cr / annual_net_cash_flow), 2)
            is_viable = net_profit_cr > 0 and roi_pct >= 12.0

            if sc["template"] == ScenarioTemplateType.BALANCED:
                baseline_roi = roi_pct

            scenario_records.append(
                FinancialScenarioRecord(
                    scenario_name=sc["name"],
                    acquisition_cost_cr=round(acquisition_cost_cr, 3),
                    construction_cost_cr=const_cost_cr,
                    total_project_cost_cr=total_project_cost_cr,
                    projected_revenue_cr=projected_revenue_cr,
                    estimated_net_profit_cr=net_profit_cr,
                    roi_pct=roi_pct,
                    break_even_years=break_even_years,
                    is_viable=is_viable,
                    assumptions_summary=sc["desc"],
                )
            )

        # ── 2. Sensitivity Analysis Matrix ──
        # Price variation: [-20%, -10%, 0%, +10%, +20%]
        # Cost variation:  [-20%, -10%, 0%, +10%, +20%]
        price_deltas = [-0.20, -0.10, 0.0, 0.10, 0.20]
        cost_deltas = [-0.20, -0.10, 0.0, 0.10, 0.20]
        matrix: Dict[str, Dict[str, float]] = {}

        for pd in price_deltas:
            p_label = f"price_{int(pd*100):+d}%"
            matrix[p_label] = {}
            for cd in cost_deltas:
                c_label = f"cost_{int(cd*100):+d}%"
                sens_sale_price = base_sale_price_sqft * (1.0 + pd)
                sens_const_cost = base_const_cost_sqft * (1.0 + cd)
                sens_const_cr = (builtup_sqft * sens_const_cost) / 1e7
                sens_total_cost = acquisition_cost_cr + (sens_const_cr * 1.19)
                sens_revenue = (builtup_sqft * sens_sale_price) / 1e7
                sens_profit = sens_revenue - sens_total_cost
                sens_roi = round((sens_profit / max(0.01, sens_total_cost)) * 100.0, 1)
                matrix[p_label][c_label] = sens_roi

        sensitivity_analysis = {
            "parameter_variations": matrix,
            "downside_stress_test_roi_pct": matrix["price_-20%"]["cost_+20%"],
            "upside_stress_test_roi_pct": matrix["price_+20%"]["cost_-20%"],
            "base_case_roi_pct": baseline_roi,
        }

        return FinancialScenarioResponse(
            parcel_id=parcel_id,
            scenarios=scenario_records,
            baseline_roi_pct=baseline_roi,
            sensitivity_analysis=sensitivity_analysis,
            disclaimer="Financial projections are preliminary engineering and feasibility models based on PMRDA benchmarks; not a statutory underwriting endorsement.",
        )

