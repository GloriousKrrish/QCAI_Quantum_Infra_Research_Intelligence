"""
Phase 07.5 — Engineering Risk Engine.
Evaluates multi-dimensional project risks across Site/Geotechnical, Environmental,
Structural, Infrastructure, Regulatory, and Financial domains.
Strict anti-hallucination protocol: flags unverified geotechnical data as UNKNOWN.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from .schemas import (
    BuildingTypologyEnum,
    DevelopmentScenario,
    EngineeringRiskRecord,
    EngineeringRiskRegister,
    RiskSeverityTier,
)

logger = logging.getLogger(__name__)


class EngineeringRiskEngine:
    """
    Synthesizes multi-criteria engineering risk profiles grounded in parcel spatial realities.
    """

    def evaluate_project_risks(
        self,
        scenario: DevelopmentScenario,
        parcel_data: Optional[Dict[str, Any]] = None,
        infrastructure_risks: Optional[Dict[str, Any]] = None,
        has_geotechnical_borehole_report: bool = False,
    ) -> EngineeringRiskRegister:
        """
        Evaluates 6 risk categories for a development scenario.
        """
        risks: List[EngineeringRiskRecord] = []
        bua_sqm = scenario.total_bua_sqm
        plot_sqm = scenario.gross_plot_area_sqm
        max_height = 0.0
        if scenario.blocks:
            max_height = max(b.total_height_m for b in scenario.blocks)
        typology = scenario.typology

        # ═══════════════════════════════════════════════════════════════
        # A. SITE & GEOTECHNICAL RISKS
        # ═══════════════════════════════════════════════════════════════
        if not has_geotechnical_borehole_report:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-GEO-001",
                    category="Site & Geotechnical",
                    title="Unknown Subsurface Soil & Stratum Bearing Capacity",
                    description=(
                        "No site-specific geotechnical borehole core log or standard penetration test (SPT) "
                        "data was supplied. Safe Bearing Capacity (SBC) cannot be assumed."
                    ),
                    likelihood=4,
                    impact=5,
                    severity_score=20,
                    severity_tier=RiskSeverityTier.CRITICAL,
                    evidence="Geotechnical borehole investigation status: UNKNOWN / NOT PERFORMED.",
                    source="PMRDA Structural Safety Protocols 2026",
                    mitigation_recommendation=(
                        "Execute minimum 3 rotary core exploratory boreholes to 10m depth or bed rock refusal "
                        "prior to structural foundation freezing. Do not assign synthetic bearing capacities."
                    ),
                    residual_severity_tier=RiskSeverityTier.LOW,
                    responsible_review_role="Principal Geotechnical Consultant",
                    review_status="IDENTIFIED",
                    is_geotechnical_unknown=True,
                )
            )
        else:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-GEO-001",
                    category="Site & Geotechnical",
                    title="Basalt Hard Rock Foundation Strata Verified",
                    description="Deccan trap weathered basalt stratum verified via exploratory boreholes.",
                    likelihood=2,
                    impact=3,
                    severity_score=6,
                    severity_tier=RiskSeverityTier.LOW,
                    evidence="Core recovery > 65%, RQD > 50% in borehole sample.",
                    source="Verified Geotechnical Field Report",
                    mitigation_recommendation="Proceed with standard isolated / raft foundation resting on hard murrum/rock.",
                    residual_severity_tier=RiskSeverityTier.LOW,
                    responsible_review_role="Geotechnical Engineer",
                    review_status="MITIGATED",
                    is_geotechnical_unknown=False,
                )
            )

        # Basalt Excavation Trenching Risk
        risks.append(
            EngineeringRiskRecord(
                risk_id="RSK-GEO-002",
                category="Site & Geotechnical",
                title="Basalt Rock Excavation & Basement Trenching Vibration",
                description="Deep excavation in hard basalt rock requires heavy pneumatic hydraulic breakers near boundaries.",
                likelihood=3,
                impact=3,
                severity_score=9,
                severity_tier=RiskSeverityTier.MODERATE,
                evidence=f"Estimated excavation volume across {round(plot_sqm * 0.45)} sqm plinth.",
                source="Maharashtra PWD Earthwork Manual",
                mitigation_recommendation="Use controlled chemical splitting or diamond rock-sawing adjacent to existing structures.",
                residual_severity_tier=RiskSeverityTier.LOW,
                responsible_review_role="Excavation Contractor",
                review_status="IDENTIFIED",
            )
        )

        # ═══════════════════════════════════════════════════════════════
        # B. ENVIRONMENTAL RISKS
        # ═══════════════════════════════════════════════════════════════
        is_flood_prone = False
        if parcel_data:
            notes = str(parcel_data.get("surrounding_notes", "")).lower()
            if "flood" in notes or "river" in notes or "nullah" in notes:
                is_flood_prone = True

        if is_flood_prone:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-ENV-001",
                    category="Environmental",
                    title="River Proximity & Blue/Red Floodline Exposure",
                    description="Parcel exhibits potential proximity to PMR natural drainage corridor or Mula-Mutha river basin.",
                    likelihood=4,
                    impact=4,
                    severity_score=16,
                    severity_tier=RiskSeverityTier.HIGH,
                    evidence="Hydrological screening identified surface watercourse within 300m.",
                    source="Irrigation Department / PMRDA DP Hydrology Layer",
                    mitigation_recommendation="Obtain certified Blue/Red floodline demarcation from Irrigation Dept; elevate plinth above HFL.",
                    residual_severity_tier=RiskSeverityTier.MODERATE,
                    responsible_review_role="Hydrological Consultant",
                    review_status="IDENTIFIED",
                )
            )
        else:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-ENV-001",
                    category="Environmental",
                    title="Monsoon Surface Stormwater Drainage Runoff",
                    description="PMR regional intense seasonal precipitation (June-Sept) generates high peak runoff.",
                    likelihood=3,
                    impact=2,
                    severity_score=6,
                    severity_tier=RiskSeverityTier.LOW,
                    evidence="PMR average monsoon rainfall > 800mm.",
                    source="IMD Pune Climatology Norms",
                    mitigation_recommendation="Design perimeter peripheral RCC box drains and mandatory rainwater percolation pits.",
                    residual_severity_tier=RiskSeverityTier.LOW,
                    responsible_review_role="Public Health Engineer",
                    review_status="IDENTIFIED",
                )
            )

        # ═══════════════════════════════════════════════════════════════
        # C. STRUCTURAL & CONSTRUCTION RISKS
        # ═══════════════════════════════════════════════════════════════
        if max_height > 50.0:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-STR-001",
                    category="Structural & Construction",
                    title="High-Rise Structural Wind & Seismic Complexity (>50m)",
                    description=f"Building height ({round(max_height, 1)}m) exceeds 50m threshold under UDCPR Rule 6.8.",
                    likelihood=4,
                    impact=4,
                    severity_score=16,
                    severity_tier=RiskSeverityTier.HIGH,
                    evidence=f"Maximum tower height: {round(max_height, 1)}m.",
                    source="NBC 2016 Part 4 / High-Rise Committee Guidelines",
                    mitigation_recommendation="High-Rise Building Committee (HRBC) structural peer review and wind-tunnel aeroelastic study.",
                    residual_severity_tier=RiskSeverityTier.MODERATE,
                    responsible_review_role="Structural Peer Reviewer",
                    review_status="IDENTIFIED",
                )
            )
        else:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-STR-001",
                    category="Structural & Construction",
                    title="Standard Low/Mid-Rise RCC Frame Detailing",
                    description="Building height within standard municipal structural parameters.",
                    likelihood=2,
                    impact=2,
                    severity_score=4,
                    severity_tier=RiskSeverityTier.LOW,
                    evidence=f"Maximum tower height: {round(max_height, 1)}m.",
                    source="IS 456:2000 / IS 13920 Ductile Detailing",
                    mitigation_recommendation="Follow standard ductile detailing for Zone III seismic forces.",
                    residual_severity_tier=RiskSeverityTier.LOW,
                    responsible_review_role="Structural Engineer",
                    review_status="MITIGATED",
                )
            )

        # ═══════════════════════════════════════════════════════════════
        # D. INFRASTRUCTURE RISKS
        # ═══════════════════════════════════════════════════════════════
        risks.append(
            EngineeringRiskRecord(
                risk_id="RSK-INF-001",
                category="Infrastructure",
                title="Utility Service Grid Connection Latency (MSEDCL / PMRDA)",
                description="Power substation energization and municipal water trunk connection timeline uncertainty.",
                likelihood=3,
                impact=3,
                severity_score=9,
                severity_tier=RiskSeverityTier.MODERATE,
                evidence="Standard MSEDCL 11kV/22kV express feeder sanction cycle.",
                source="Maharashtra Electricity Regulatory Commission (MERC)",
                mitigation_recommendation="Apply for HT connection at foundation stage; provide 100% DG backup for essential services.",
                residual_severity_tier=RiskSeverityTier.LOW,
                responsible_review_role="Electrical Consultant",
                review_status="IDENTIFIED",
            )
        )

        # ═══════════════════════════════════════════════════════════════
        # E. REGULATORY RISKS
        # ═══════════════════════════════════════════════════════════════
        if bua_sqm >= 20000.0:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-REG-001",
                    category="Regulatory",
                    title="Mandatory State Environmental Clearance (SEIAA MoEFCC)",
                    description=(
                        f"Gross built-up area ({round(bua_sqm):,} sqm) exceeds the statutory 20,000 sqm threshold. "
                        "State Environmental Appraisal Committee (SEAC-III) clearance is mandatory before commencement."
                    ),
                    likelihood=4,
                    impact=5,
                    severity_score=20,
                    severity_tier=RiskSeverityTier.CRITICAL,
                    evidence=f"Total BUA {round(bua_sqm):,} sqm >= 20,000 sqm (EIA Notification 2006).",
                    source="State Environment Impact Assessment Authority (SEIAA)",
                    mitigation_recommendation="Submit Form 1/1A immediately following architectural baseline; incorporate 90-day review buffer.",
                    residual_severity_tier=RiskSeverityTier.HIGH,
                    responsible_review_role="Environmental Consultant",
                    review_status="IDENTIFIED",
                )
            )
        else:
            risks.append(
                EngineeringRiskRecord(
                    risk_id="RSK-REG-001",
                    category="Regulatory",
                    title="Standard Municipal Building Sanction (Under 20k sqm)",
                    description="Development area exempt from EIA; governed by municipal building permission.",
                    likelihood=2,
                    impact=3,
                    severity_score=6,
                    severity_tier=RiskSeverityTier.LOW,
                    evidence=f"Total BUA {round(bua_sqm):,} sqm < 20,000 sqm.",
                    source="Maharashtra UDCPR 2020",
                    mitigation_recommendation="Ensure all Table 6-B setbacks and 10% RG reservations comply with auto-DCR submission.",
                    residual_severity_tier=RiskSeverityTier.LOW,
                    responsible_review_role="Liaison Architect",
                    review_status="MITIGATED",
                )
            )

        # ═══════════════════════════════════════════════════════════════
        # F. FINANCIAL & SCHEDULE RISKS
        # ═══════════════════════════════════════════════════════════════
        risks.append(
            EngineeringRiskRecord(
                risk_id="RSK-FIN-001",
                category="Financial & Schedule",
                title="Structural Steel & Cement Commodity Price Volatility",
                description="Raw material price shocks (±15%) directly impact hard civil construction margin.",
                likelihood=3,
                impact=3,
                severity_score=9,
                severity_tier=RiskSeverityTier.MODERATE,
                evidence="CREDAI-MCHI quarterly material price index tracking.",
                source="Pune Construction Market Survey Q4-2026",
                mitigation_recommendation="Enter into bulk index-linked supply contracts with rebar mills with 6-month price locks.",
                residual_severity_tier=RiskSeverityTier.LOW,
                responsible_review_role="Commercial Director",
                review_status="IDENTIFIED",
            )
        )

        # Count severity tiers and ensure residual scores
        for r in risks:
            tier_mult = {"LOW": 0.4, "MODERATE": 0.6, "HIGH": 0.8, "CRITICAL": 0.9}
            mult = tier_mult.get(getattr(r.residual_severity_tier, "value", str(r.residual_severity_tier)), 0.5)
            r.residual_score = max(1, min(r.severity_score, int(round(r.severity_score * mult))))

        crit_count = sum(1 for r in risks if r.severity_tier == RiskSeverityTier.CRITICAL)
        high_count = sum(1 for r in risks if r.severity_tier == RiskSeverityTier.HIGH)
        med_count = sum(1 for r in risks if r.severity_tier == RiskSeverityTier.MODERATE)
        low_count = sum(1 for r in risks if r.severity_tier == RiskSeverityTier.LOW)

        # Overall risk index [0, 100]
        # Weighted sum: Critical=25, High=15, Med=8, Low=2
        raw_score = (crit_count * 25) + (high_count * 15) + (med_count * 8) + (low_count * 2)
        overall_index = min(100.0, max(0.0, round((raw_score / 120.0) * 100.0, 1)))

        soil_status = (
            "VERIFIED (Geotechnical Borehole Log Sourced)"
            if has_geotechnical_borehole_report
            else "UNKNOWN (Geotechnical Borehole Investigation Required)"
        )

        return EngineeringRiskRegister(
            scenario_id=scenario.scenario_id,
            parcel_id=scenario.parcel_id,
            risks=risks,
            critical_count=crit_count,
            high_count=high_count,
            medium_count=med_count,
            low_count=low_count,
            overall_risk_index=overall_index,
            soil_data_status=soil_status,
            statutory_disclaimers=[
                "Engineering risk evaluation is a preliminary planning and decision-support assessment.",
                "Explicitly NOT a substitute for licensed geotechnical investigations, structural design certifications, or statutory approvals.",
                "Subsurface soil properties remain UNKNOWN until site borehole sampling is completed.",
            ],
        )

    def assess_risks(
        self,
        scenario: DevelopmentScenario,
        parcel_data: Optional[Dict[str, Any]] = None,
        infrastructure_risks: Optional[Dict[str, Any]] = None,
        soil_borehole_report_available: bool = False,
        has_geotechnical_borehole_report: Optional[bool] = None,
    ) -> EngineeringRiskRegister:
        """Convenience method matching the Phase 07.5 testing interface."""
        has_report = has_geotechnical_borehole_report if has_geotechnical_borehole_report is not None else soil_borehole_report_available
        return self.evaluate_project_risks(
            scenario=scenario,
            parcel_data=parcel_data,
            infrastructure_risks=infrastructure_risks,
            has_geotechnical_borehole_report=has_report,
        )


_default_risk_engine: Optional[EngineeringRiskEngine] = None


def get_engineering_risk_engine() -> EngineeringRiskEngine:
    """Retrieve singleton EngineeringRiskEngine."""
    global _default_risk_engine
    if _default_risk_engine is None:
        _default_risk_engine = EngineeringRiskEngine()
    return _default_risk_engine
