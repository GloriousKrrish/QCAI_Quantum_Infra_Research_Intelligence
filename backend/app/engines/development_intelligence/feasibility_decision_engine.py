"""
QUANTUM ESTATE X — DEVELOPMENT INTELLIGENCE ENGINE (PHASE 07.6)
Feasibility Decision Engine: Deterministic Statutory & Engineering Gatekeeper
Classifies development feasibility into 6 rigorous, mutually exclusive tiers.
Enforces non-negotiable fatal blocker logic (zoning, road width, floodline, hill slopes).
"""

from typing import List, Dict, Any, Tuple, Optional
from .schemas import (
    DevelopmentScenario,
    FeasibilityClassificationEnum,
    BuildingTypologyEnum
)


class FeasibilityDecisionEngine:
    """
    Deterministic rule engine evaluating statutory constraints, access adequacy,
    geotechnical verification status, and environmental restrictions.
    """

    def evaluate_decision(
        self,
        scenario: DevelopmentScenario,
        regulatory_data: Optional[Dict[str, Any]] = None,
        infrastructure_data: Optional[Dict[str, Any]] = None,
        site_constraints_data: Optional[Dict[str, Any]] = None,
        has_geotechnical_borehole_report: bool = False,
        data_confidence_score: float = 0.85
    ) -> Tuple[FeasibilityClassificationEnum, bool, List[str], List[str], List[str]]:
        """
        Evaluates deterministic gating rules.
        Returns:
            (classification, has_fatal_blockers, fatal_blockers, conditional_requirements, recommended_investigations)
        """
        fatal_blockers: List[str] = []
        conditional_requirements: List[str] = []
        recommended_investigations: List[str] = []

        plot_sqm = scenario.gross_plot_area_sqm
        bua_sqm = scenario.total_built_up_area_sqm or (plot_sqm * scenario.fsi_consumed)
        typology = scenario.typology

        # ---------------------------------------------------------
        # 1. FATAL BLOCKER 1: Regulatory Land-Use Permissibility
        # ---------------------------------------------------------
        if regulatory_data:
            is_permitted = regulatory_data.get("is_permitted", True)
            zoning_status = regulatory_data.get("zoning_status", "PERMITTED")
            if not is_permitted or zoning_status == "PROHIBITED":
                fatal_blockers.append(
                    f"STATUTORY PROHIBITION: Typology '{typology.value}' is strictly prohibited under zoning regulations."
                )

        # ---------------------------------------------------------
        # 2. FATAL BLOCKER 2: Approach Road Width Inadequacy
        # ---------------------------------------------------------
        # Road width requirement under UDCPR Maharashtra Table 6A:
        # High-rise (height > 24m) or Commercial/IT/Industrial: Minimum 9.0m or 12.0m
        # Basic residential: Minimum 6.0m
        road_width_m = 12.0  # default assumption if not in infra data
        if infrastructure_data and "road_width_m" in infrastructure_data:
            road_width_m = float(infrastructure_data["road_width_m"])
        elif infrastructure_data and "access_road_width_m" in infrastructure_data:
            road_width_m = float(infrastructure_data["access_road_width_m"])

        min_road_required = 6.0
        if typology in [BuildingTypologyEnum.COMMERCIAL_OFFICE, BuildingTypologyEnum.RETAIL_COMMERCIAL]:
            min_road_required = 9.0
        elif typology in [BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING, BuildingTypologyEnum.WAREHOUSE_LOGISTICS]:
            min_road_required = 12.0

        building_height_m = (scenario.num_floors * 3.1) if scenario.num_floors else 15.0
        if building_height_m > 24.0 and min_road_required < 12.0:
            min_road_required = 12.0
        if building_height_m > 50.0 and min_road_required < 18.0:
            min_road_required = 18.0

        if road_width_m < min_road_required:
            fatal_blockers.append(
                f"INSUFFICIENT ROAD WIDTH: Access road width of {road_width_m:.1f}m is below the mandatory UDCPR threshold of {min_road_required:.1f}m for {typology.value} / height {building_height_m:.1f}m."
            )

        # ---------------------------------------------------------
        # 3. FATAL BLOCKER 3: Environmental & Natural Hazards (Flood / Hill Slope)
        # ---------------------------------------------------------
        constraints = scenario.site_constraints or []
        for c in constraints:
            c_lower = c.lower()
            if "blue line" in c_lower or "floodline" in c_lower or "river flood" in c_lower:
                fatal_blockers.append(
                    "ENVIRONMENTAL PROHIBITION: Site footprint encroaches into statutory River Blue Floodline (Prohibited Construction Zone under Irrigation Dept. norms)."
                )
            if "bdp" in c_lower or "biodiversity park" in c_lower or "hill-slope no-dev" in c_lower:
                fatal_blockers.append(
                    "ECOLOGICAL PROHIBITION: Site is designated as Hill-Top / Hill-Slope Biodiversity Park (BDP) with zero development permissible under PMC DP."
                )

        # ---------------------------------------------------------
        # 4. CONDITIONAL REQUIREMENTS (Statutory Permits & Clearances)
        # ---------------------------------------------------------
        # Environmental Clearance (MoEFCC / SEIAA) mandatory if BUA >= 20,000 sqm
        if bua_sqm >= 20000.0:
            conditional_requirements.append(
                "Prior Environmental Clearance (EC) from State Level Environment Impact Assessment Authority (SEIAA) required (BUA >= 20,000 m²)."
            )

        # Fire Safety NOC required if height > 15m
        if building_height_m >= 15.0:
            conditional_requirements.append(
                f"Directorate of Maharashtra Fire Services NOC required for high-rise structure (Height {building_height_m:.1f}m >= 15m)."
            )

        # Aviation NOC (AAI) if height > 30m or near Pune airport funnel
        if building_height_m >= 30.0:
            conditional_requirements.append(
                "Airport Authority of India (AAI) Height Clearance NOC required."
            )

        # TDR / Premium FSI approval
        if scenario.fsi_consumed > 1.10:
            conditional_requirements.append(
                f"Purchase of Transferable Development Rights (TDR) and Payment of Ancillary FSI Premium to Planning Authority required for FSI {scenario.fsi_consumed:.2f}."
            )

        # ---------------------------------------------------------
        # 5. INVESTIGATION REQUIREMENTS (Geotechnical & Utility Verification)
        # ---------------------------------------------------------
        if not has_geotechnical_borehole_report:
            recommended_investigations.append(
                "MANDATORY GEOTECHNICAL INVESTIGATION: Safe Bearing Capacity (SBC) is unverified. Subsoil investigation with minimum 3 boreholes down to hard basalt bedrock required prior to structural foundation sign-off."
            )

        if road_width_m < 15.0:
            recommended_investigations.append(
                "Physical Total Station survey of right-of-way (ROW) to confirm municipal road widening line reservations."
            )

        if bua_sqm >= 10000.0:
            recommended_investigations.append(
                "MSEDCL formal power feasibility letter for 11kV/22kV distribution transformer substation clearance."
            )

        # ---------------------------------------------------------
        # 6. DETERMINISTIC CLASSIFICATION RESOLUTION
        # ---------------------------------------------------------
        if len(fatal_blockers) > 0:
            classification = FeasibilityClassificationEnum.BLOCKED_BY_VERIFIED_CONSTRAINTS
            has_fatal = True
        elif not has_geotechnical_borehole_report or data_confidence_score < 0.60:
            classification = FeasibilityClassificationEnum.REQUIRES_FURTHER_INVESTIGATION
            has_fatal = False
        elif len(conditional_requirements) > 0:
            classification = FeasibilityClassificationEnum.CONDITIONALLY_FEASIBLE
            has_fatal = False
        elif data_confidence_score < 0.80:
            classification = FeasibilityClassificationEnum.INDICATIVE_FEASIBILITY_ONLY
            has_fatal = False
        elif plot_sqm <= 0 or bua_sqm <= 0:
            classification = FeasibilityClassificationEnum.INSUFFICIENT_DATA
            has_fatal = False
        else:
            classification = FeasibilityClassificationEnum.FEASIBLE_WITH_VERIFIED_INPUTS
            has_fatal = False

        return classification, has_fatal, fatal_blockers, conditional_requirements, recommended_investigations


_feasibility_decision_engine_instance: Optional[FeasibilityDecisionEngine] = None

def get_feasibility_decision_engine() -> FeasibilityDecisionEngine:
    global _feasibility_decision_engine_instance
    if _feasibility_decision_engine_instance is None:
        _feasibility_decision_engine_instance = FeasibilityDecisionEngine()
    return _feasibility_decision_engine_instance
