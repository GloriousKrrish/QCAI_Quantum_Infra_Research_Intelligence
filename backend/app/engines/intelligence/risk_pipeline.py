"""
risk_pipeline.py - Comprehensive Multi-Dimensional Real Estate Risk Engine.

Phase 05.8 Intelligence Integration Layer:
Evaluates environmental hazards, regulatory friction, infrastructure deficits,
financial sensitivity, and data uncertainty risks across Pune micro-markets.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any

from backend.app.engines.geospatial.geographic_queries import check_environmental_and_zoning_constraints
from .config import RiskLevel, RiskWeightsConfig
from .schemas import NormalizedParcelData, RiskEvaluationResponse, RiskFactorItem


class RiskIntelligencePipeline:
    """
    Evaluates multi-dimensional land development and acquisition risks.
    """

    @classmethod
    def evaluate(
        cls,
        parcel: NormalizedParcelData,
        custom_weights: Optional[RiskWeightsConfig] = None,
    ) -> RiskEvaluationResponse:
        weights = custom_weights or RiskWeightsConfig()
        env_res = check_environmental_and_zoning_constraints(parcel.latitude, parcel.longitude)
        raw = parcel.raw_metadata

        # ── 1. Environmental Hazard Risk ──────────────────────────────────────
        flood_info = env_res.get("flood_hazard", {})
        env_pen = float(raw.get("environmental_hazard_penalty") or 0.0)
        is_flood = bool(flood_info.get("in_flood_zone", False) or raw.get("is_flood_zone", False) or raw.get("flood_hazard_detected", False) or env_pen >= 50.0)
        
        slope_info = env_res.get("slope_hazard", {})
        slope_val = float(raw.get("slope_deg") or 0.0)
        is_slope = bool(slope_info.get("is_steep_slope", False) or raw.get("is_steep_slope", False) or slope_val > 15.0)

        env_risk = max(15.0, env_pen)
        if is_flood:
            env_risk += 40.0
        if is_slope:
            env_risk += 20.0
        env_risk = min(100.0, env_risk)

        # ── 2. Regulatory & Zoning Risk ──────────────────────────────────────
        defence_info = env_res.get("defence_restriction", {})
        is_defence = bool(defence_info.get("restricted", False) or raw.get("is_defence_buffer", False) or raw.get("defence_buffer_violation", False))

        reg_risk = 20.0
        if is_defence:
            reg_risk += 60.0
        if parcel.zone_type in ("agricultural", "green_belt", "forest"):
            reg_risk += 40.0
        elif parcel.zone_type == "industrial":
            reg_risk += 15.0
        reg_risk = min(100.0, reg_risk)

        # ── 3. Infrastructure Deficit Risk ───────────────────────────────────
        water_score = float(raw.get("water_score", 75.0))
        if water_score > 1.0:
            water_score /= 100.0
        elec_score = float(raw.get("electricity_score", 80.0))
        if elec_score > 1.0:
            elec_score /= 100.0
        road_score = float(raw.get("road_score", 70.0))
        if road_score > 1.0:
            road_score /= 100.0

        infra_deficit = ((1.0 - water_score) * 40.0) + ((1.0 - elec_score) * 30.0) + ((1.0 - road_score) * 30.0)
        infra_risk = min(100.0, max(10.0, infra_deficit))

        # ── 4. Financial Sensitivity Risk ────────────────────────────────────
        price_per_acre = parcel.price_per_acre_crore
        if price_per_acre > 3.0:
            fin_risk = 65.0
        elif price_per_acre > 2.0:
            fin_risk = 45.0
        else:
            fin_risk = 25.0

        # ── 5. Data Uncertainty Risk ─────────────────────────────────────────
        data_risk = max(5.0, 100.0 - parcel.data_completeness_pct)

        # ── Composite Risk Calculation ───────────────────────────────────────
        w_dict = weights.to_dict()
        composite_risk = (
            env_risk * w_dict["environmental_hazard"]
            + reg_risk * w_dict["regulatory_zoning"]
            + infra_risk * w_dict["infrastructure_deficit"]
            + fin_risk * w_dict["financial_sensitivity"]
            + data_risk * w_dict["data_uncertainty"]
        ) / 100.0

        composite_risk = round(max(0.0, min(100.0, composite_risk)), 1)

        # ── Overall Severity Tier ────────────────────────────────────────────
        if composite_risk <= 25.0:
            level = RiskLevel.LOW.value
        elif composite_risk <= 50.0:
            level = RiskLevel.MODERATE.value
        elif composite_risk <= 75.0:
            level = RiskLevel.ELEVATED.value
        else:
            level = RiskLevel.HIGH.value

        dimensions: List[RiskFactorItem] = [
            RiskFactorItem(
                dimension="Environmental Hazards",
                risk_score_0_to_100=round(env_risk, 1),
                weight=w_dict["environmental_hazard"],
                severity="HIGH" if env_risk > 60 else "MODERATE" if env_risk > 30 else "LOW",
                details=f"Flood zone: {is_flood}; Hill slope / BDP: {is_slope}",
                mitigation_recommendation="Conduct localized hydrologic and geotechnical surveys prior to planning.",
            ),
            RiskFactorItem(
                dimension="Regulatory & Statutory Zoning",
                risk_score_0_to_100=round(reg_risk, 1),
                weight=w_dict["regulatory_zoning"],
                severity="HIGH" if reg_risk > 60 else "MODERATE" if reg_risk > 30 else "LOW",
                details=f"Zone: {parcel.zone_type.upper()}; Defence buffer restriction: {is_defence}",
                mitigation_recommendation="Verify PMRDA DP reservations and obtain No-Objection Certificates.",
            ),
            RiskFactorItem(
                dimension="Civic Infrastructure Deficit",
                risk_score_0_to_100=round(infra_risk, 1),
                weight=w_dict["infrastructure_deficit"],
                severity="HIGH" if infra_risk > 60 else "MODERATE" if infra_risk > 30 else "LOW",
                details=f"Water index: {water_score:.2f}, Electricity index: {elec_score:.2f}, Road index: {road_score:.2f}",
                mitigation_recommendation="Budget for dedicated on-site water treatment plants and captive transformers.",
            ),
            RiskFactorItem(
                dimension="Financial Capital Sensitivity",
                risk_score_0_to_100=round(fin_risk, 1),
                weight=w_dict["financial_sensitivity"],
                severity="HIGH" if fin_risk > 60 else "MODERATE" if fin_risk > 30 else "LOW",
                details=f"Acquisition intensity: ₹{price_per_acre:.2f} Cr/acre",
                mitigation_recommendation="Structure phased acquisition tranches to minimize early debt service.",
            ),
            RiskFactorItem(
                dimension="Data Completeness & Uncertainty",
                risk_score_0_to_100=round(data_risk, 1),
                weight=w_dict["data_uncertainty"],
                severity="HIGH" if data_risk > 50 else "MODERATE" if data_risk > 20 else "LOW",
                details=f"Input completeness: {parcel.data_completeness_pct:.1f}%",
                mitigation_recommendation="Supplement desk research with field verification and title searches.",
            ),
        ]

        summary = (
            f"Risk index for '{parcel.name}': {composite_risk:.1f}/100 ({level}). "
            f"Highest risk contributor: {max(dimensions, key=lambda d: d.risk_score_0_to_100).dimension}. "
            f"Statutory friction index: {reg_risk:.1f}/100."
        )

        return RiskEvaluationResponse(
            parcel_id=parcel.parcel_id,
            composite_risk_score=composite_risk,
            overall_risk_level=level,
            dimensions=dimensions,
            flood_hazard_detected=is_flood,
            hill_slope_hazard_detected=is_slope,
            defence_buffer_violation=is_defence,
            regulatory_friction_index=round(reg_risk, 1),
            scientific_summary=summary,
        )
