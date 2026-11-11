"""
Phase 07.4 — Cost Scenario & Sensitivity Modeling Engine.
Generates LOW / BASE / HIGH cost scenarios, executes parametric commodity sensitivity analyses,
and bridges construction CAPEX to the Phase 05/01 financial feasibility models.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import logging
import uuid
from typing import Any, Dict, List, Optional, Tuple

from .config import SQFT_PER_SQM
from .construction_cost_engine import ConstructionCostEngine, get_construction_cost_engine
from .schemas import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    ComprehensiveCostEstimateResponse,
    CostEstimateRequest,
    CostScenarioTierItem,
    DevelopmentScenario,
    SensitivityAnalysisReport,
    SensitivityVariableImpact,
)

logger = logging.getLogger(__name__)


class CostScenarioEngine:
    """
    Synthesizes multi-tier cost scenarios, sensitivity matrices, and financial integration payloads.
    """

    def __init__(
        self,
        cost_engine: Optional[ConstructionCostEngine] = None,
    ) -> None:
        self.cost_engine = cost_engine or get_construction_cost_engine()

    def generate_comprehensive_estimate(
        self,
        scenario: DevelopmentScenario,
        request: Optional[CostEstimateRequest] = None,
        land_price_crore: float = 0.0,
    ) -> ComprehensiveCostEstimateResponse:
        """
        Produce a complete construction cost estimate with 3 scenario tiers, sensitivity analysis, and financial bridge.
        """
        req = request or CostEstimateRequest(scenario_id=scenario.scenario_id)
        area_basis = req.area_basis
        contingency_pct = req.contingency_pct
        gst_pct = req.gst_rate_pct
        quality_tier = req.quality_tier

        # 1. Base Cost Execution
        base_components, base_cost_cr, base_cost_sqft, mat_summary, labour_summary = (
            self.cost_engine.estimate_scenario_cost(
                scenario=scenario,
                area_basis=area_basis,
                contingency_pct=contingency_pct,
                gst_rate_pct=gst_pct,
                custom_rate_overrides=req.custom_rate_overrides,
                quality_tier=quality_tier,
            )
        )

        basis_area_sqft = mat_summary.basis_area_sqft
        basis_area_sqm = mat_summary.basis_area_sqm
        base_cost_sqm = round(base_cost_sqft * 10.7639, 2)

        # 2. Synthesize LOW, BASE, and HIGH Cost Scenarios
        # Category sub-aggregations for BASE
        hard_cr = sum(c.estimated_cost_crore for c in base_components if c.category in (
            "SITE_PREPARATION", "EXCAVATION_EARTHWORK", "FOUNDATION_SUBSTRUCTURE",
            "RCC_SUPERSTRUCTURE", "STRUCTURAL_STEEL_REINFORCEMENT", "MASONRY_BLOCKWORK",
            "ROOFING_AND_PARAPET", "WATERPROOFING"
        ))
        mep_cr = sum(c.estimated_cost_crore for c in base_components if c.category in (
            "ELECTRICAL_SYSTEMS", "PLUMBING_AND_SANITARY", "HVAC_SYSTEMS", "FIRE_FIGHTING_SAFETY", "LIFTS_VERTICAL_TRANSPORT"
        ))
        finishes_cr = sum(c.estimated_cost_crore for c in base_components if c.category in (
            "DOORS_AND_WINDOWS", "FLOORING_AND_TILING", "PLASTERING_AND_PAINTING"
        ))
        ext_cr = sum(c.estimated_cost_crore for c in base_components if c.category in (
            "EXTERNAL_DEVELOPMENT", "LANDSCAPING_HORTICULTURE", "SITE_UTILITIES_INFRA"
        ))
        cont_cr = sum(c.estimated_cost_crore for c in base_components if c.category == "CONTINGENCY_ALLOWANCE")
        gst_base_cr = round(base_cost_cr * (gst_pct / 100.0), 3)

        base_tier = CostScenarioTierItem(
            scenario_tier="BASE_COST",
            total_construction_cost_crore=base_cost_cr,
            blended_cost_per_sqft=base_cost_sqft,
            blended_cost_per_sqm=base_cost_sqm,
            hard_cost_crore=round(hard_cr, 3),
            mep_cost_crore=round(mep_cr, 3),
            finishes_cost_crore=round(finishes_cr, 3),
            external_infra_cost_crore=round(ext_cr, 3),
            contingency_crore=round(cont_cr, 3),
            gst_tax_crore=gst_base_cr,
            assumptions=[
                "Standard market specification conforming to NBC 2016 and PWD SSR 2024-2026.",
                f"Contingency allowance set at {contingency_pct}%.",
                f"GST on construction contracts estimated at {gst_pct}%.",
            ],
        )

        # LOW COST SCENARIO (-12% cost: Economy finishes, value engineered MEP, 3% contingency)
        low_cost_cr = round(base_cost_cr * 0.88, 3)
        low_cost_sqft = round(base_cost_sqft * 0.88, 2)
        low_cost_sqm = round(low_cost_sqft * 10.7639, 2)
        low_tier = CostScenarioTierItem(
            scenario_tier="LOW_COST",
            total_construction_cost_crore=low_cost_cr,
            blended_cost_per_sqft=low_cost_sqft,
            blended_cost_per_sqm=low_cost_sqm,
            hard_cost_crore=round(hard_cr * 0.95, 3),
            mep_cost_crore=round(mep_cr * 0.85, 3),
            finishes_cost_crore=round(finishes_cr * 0.80, 3),
            external_infra_cost_crore=round(ext_cr * 0.90, 3),
            contingency_crore=round(cont_cr * 0.60, 3),
            gst_tax_crore=round(low_cost_cr * (gst_pct / 100.0), 3),
            assumptions=[
                "Economy finishes (ceramic tiles instead of large vitrified, standard aluminum sections).",
                "Value-engineered MEP layout and optimized vertical transport dispatch.",
                "Contingency reduced to 3.0% under strict turn-key EPC contract.",
            ],
        )

        # HIGH COST SCENARIO (+18% cost: Premium finishes, higher MEP redundancy, 8% contingency)
        high_cost_cr = round(base_cost_cr * 1.18, 3)
        high_cost_sqft = round(base_cost_sqft * 1.18, 2)
        high_cost_sqm = round(high_cost_sqft * 10.7639, 2)
        high_tier = CostScenarioTierItem(
            scenario_tier="HIGH_COST",
            total_construction_cost_crore=high_cost_cr,
            blended_cost_per_sqft=high_cost_sqft,
            blended_cost_per_sqm=high_cost_sqm,
            hard_cost_crore=round(hard_cr * 1.10, 3),
            mep_cost_crore=round(mep_cr * 1.25, 3),
            finishes_cost_crore=round(finishes_cr * 1.30, 3),
            external_infra_cost_crore=round(ext_cr * 1.15, 3),
            contingency_crore=round(cont_cr * 1.60, 3),
            gst_tax_crore=round(high_cost_cr * (gst_pct / 100.0), 3),
            assumptions=[
                "High-specification finishes (imported glazed surfaces, DGU acoustic glazing).",
                "N+1 redundancy on MEP chillers and 100% full DG power backup.",
                "Expanded 8.0% contingency accounting for potential raw material inflation shocks.",
            ],
        )

        scenarios_range = {
            "LOW_COST": low_tier,
            "BASE_COST": base_tier,
            "HIGH_COST": high_tier,
        }

        # 3. Parametric Sensitivity Analysis Matrix
        sensitivity_matrix: List[SensitivityVariableImpact] = []
        steel_cost_cr = next((c.estimated_cost_crore for c in base_components if c.component_id == "c05_rebar_steel"), base_cost_cr * 0.15)
        conc_cost_cr = next((c.estimated_cost_crore for c in base_components if c.component_id == "c04_rcc_super"), base_cost_cr * 0.14)
        labour_cost_cr = labour_summary.total_labour_cost_crore

        # Define variations for sensitivity evaluation
        variables = [
            ("Reinforcement Steel Market Price", "₹68,500 / MT", steel_cost_cr),
            ("Ready Mix Concrete & Cement Price", "₹5,200 / m³", conc_cost_cr),
            ("Construction Labour Wage Index", "₹950 / skilled day", labour_cost_cr),
        ]

        for var_name, base_val, component_cost in variables:
            for pct in (-20.0, -10.0, 10.0, 20.0):
                delta_cr = round(component_cost * (pct / 100.0), 3)
                new_tot_cr = round(base_cost_cr + delta_cr, 3)
                new_sqft = round((new_tot_cr * 10_000_000.0) / max(1.0, basis_area_sqft), 2)
                sensitivity_matrix.append(
                    SensitivityVariableImpact(
                        variable_name=var_name,
                        base_value=base_val,
                        variation_pct=pct,
                        resulting_total_cost_crore=new_tot_cr,
                        resulting_cost_per_sqft=new_sqft,
                        cost_delta_crore=delta_cr,
                    )
                )

        sensitivity_report = SensitivityAnalysisReport(
            scenario_id=scenario.scenario_id,
            baseline_cost_crore=base_cost_cr,
            baseline_cost_per_sqft=base_cost_sqft,
            sensitivity_matrix=sensitivity_matrix,
            risk_summary=(
                f"Total project construction capex exhibits highest sensitivity to Steel Reinforcement "
                f"(±20% shock shifts project budget by ₹{abs(round(steel_cost_cr * 0.20, 2))} Cr) "
                f"followed by Labour Wages (±20% shock shifts budget by ₹{abs(round(labour_cost_cr * 0.20, 2))} Cr)."
            ),
        )

        # 4. Financial Feasibility Bridge Object
        # Sourced from micro-market selling rates in Pune
        selling_rate_map = {
            BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: 5200.0,
            BuildingTypologyEnum.RESIDENTIAL_STANDARD: 6800.0,
            BuildingTypologyEnum.RESIDENTIAL_PREMIUM: 11500.0,
            BuildingTypologyEnum.COMMERCIAL_OFFICE: 9500.0,
            BuildingTypologyEnum.RETAIL_COMMERCIAL: 14000.0,
            BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: 4200.0,
            BuildingTypologyEnum.WAREHOUSE_LOGISTICS: 3600.0,
            BuildingTypologyEnum.MIXED_USE_INTEGRATED: 8500.0,
            BuildingTypologyEnum.INSTITUTIONAL: 5500.0,
        }
        sell_rate = selling_rate_map.get(scenario.typology, 7000.0)
        est_gdv_cr = round((basis_area_sqft * sell_rate) / 10_000_000.0, 2)
        statutory_approvals_cr = round(base_cost_cr * 0.06, 2)  # ~6% for municipal scrutiny & premium fees
        total_project_inv_cr = round(land_price_crore + base_cost_cr + statutory_approvals_cr, 2)
        margin_cr = round(est_gdv_cr - total_project_inv_cr, 2)
        roi_pct = round((margin_cr / max(0.1, total_project_inv_cr)) * 100.0, 1)

        financial_bridge = {
            "construction_capex_crore": base_cost_cr,
            "blended_cost_per_sqft": base_cost_sqft,
            "land_acquisition_cost_crore": land_price_crore,
            "statutory_approvals_cost_crore": statutory_approvals_cr,
            "contingency_crore": round(cont_cr, 2),
            "total_project_investment_crore": total_project_inv_cr,
            "projected_gdv_crore": est_gdv_cr,
            "estimated_gross_margin_crore": margin_cr,
            "estimated_roi_pct": roi_pct,
            "project_duration_months": scenario.estimated_duration_months or 24,
            "area_basis": str(area_basis),
            "chargeable_area_sqft": round(basis_area_sqft, 0),
        }

        # 5. Cryptographic Provenance Hash
        execution_id = f"cst_{uuid.uuid4().hex[:8]}"
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        prov_dict = {
            "execution_id": execution_id,
            "scenario_id": scenario.scenario_id,
            "total_cost_crore": base_cost_cr,
            "blended_cost_per_sqft": base_cost_sqft,
            "quality_tier": quality_tier,
            "area_basis": str(area_basis),
        }
        prov_hash = hashlib.sha256(json.dumps(prov_dict, sort_keys=True).encode("utf-8")).hexdigest()

        return ComprehensiveCostEstimateResponse(
            execution_id=execution_id,
            scenario_id=scenario.scenario_id,
            parcel_id=scenario.parcel_id,
            typology=scenario.typology,
            area_basis=area_basis,
            basis_area_sqft=round(basis_area_sqft, 2),
            basis_area_sqm=round(basis_area_sqm, 2),
            total_cost_crore=base_cost_cr,
            blended_cost_per_sqft=base_cost_sqft,
            blended_cost_per_sqm=base_cost_sqm,
            components=base_components,
            material_summary=mat_summary,
            labour_equipment_summary=labour_summary,
            scenarios_range=scenarios_range,
            sensitivity_analysis=sensitivity_report,
            financial_bridge=financial_bridge,
            provenance_hash=prov_hash,
            engine_version="Phase 07.4 (Q4-2026)",
            created_at=now_iso,
        )


# Global singleton
_cost_scenario_engine: Optional[CostScenarioEngine] = None


def get_cost_scenario_engine() -> CostScenarioEngine:
    """Obtain or initialize the singleton CostScenarioEngine."""
    global _cost_scenario_engine
    if _cost_scenario_engine is None:
        _cost_scenario_engine = CostScenarioEngine()
    return _cost_scenario_engine

