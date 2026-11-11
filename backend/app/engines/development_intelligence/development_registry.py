"""
Phase 07.1 — Statutory Development Control Registry.
Encapsulates Maharashtra UDCPR 2020 Tables 6-A, 6-B, and marginal setback rules.
Strictly parameterizes regulations; no hardcoded single FSI across Pune.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from .config import (
    DEFAULT_CONSERVATIVE_ROAD_WIDTH_M,
    MANDATORY_AMENITY_SPACE_PCT,
    MANDATORY_RG_OPEN_SPACE_PCT,
    PREMIUM_FSI_ASR_RATE_PCT,
    ROAD_WIDTH_TIERS,
    STATUTORY_REFERENCES,
)
from .schemas import (
    FSIEntitlementBreakdown,
    GroundCoverageNorms,
    HeightRestrictionDetails,
    LandUseZone,
    PlanningAuthority,
    RegulatoryConfidence,
    RegulatoryParameterRecord,
    SetbackRequirements,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════
# 1. UDCPR 2020 TABLE 6-A: FSI AS A FUNCTION OF ROAD WIDTH
# ═══════════════════════════════════════════════════════════════════════

# Structure: min_road_m, max_road_m, base_fsi, max_premium_fsi, max_tdr, max_total_potential_fsi
UDCPR_TABLE_6A_MUNICIPAL: List[Dict[str, float]] = [
    {"min_w": 0.0, "max_w": 8.99, "base": 1.10, "premium": 0.00, "tdr": 0.00, "max_potential": 1.10},
    {"min_w": 9.0, "max_w": 11.99, "base": 1.10, "premium": 0.30, "tdr": 0.40, "max_potential": 1.80},
    {"min_w": 12.0, "max_w": 14.99, "base": 1.20, "premium": 0.40, "tdr": 0.65, "max_potential": 2.25},
    {"min_w": 15.0, "max_w": 17.99, "base": 1.20, "premium": 0.50, "tdr": 0.75, "max_potential": 2.45},
    {"min_w": 18.0, "max_w": 23.99, "base": 1.20, "premium": 0.50, "tdr": 0.90, "max_potential": 2.60},
    {"min_w": 24.0, "max_w": 29.99, "base": 1.30, "premium": 0.50, "tdr": 1.10, "max_potential": 2.90},
    {"min_w": 30.0, "max_w": 999.0, "base": 1.40, "premium": 0.50, "tdr": 1.40, "max_potential": 3.30},
]

# In PMRDA regional rural zones outside municipal limits, base FSI is calibrated to regional planning norms
UDCPR_TABLE_6A_REGIONAL: List[Dict[str, float]] = [
    {"min_w": 0.0, "max_w": 8.99, "base": 1.00, "premium": 0.00, "tdr": 0.00, "max_potential": 1.00},
    {"min_w": 9.0, "max_w": 11.99, "base": 1.00, "premium": 0.20, "tdr": 0.20, "max_potential": 1.40},
    {"min_w": 12.0, "max_w": 14.99, "base": 1.10, "premium": 0.30, "tdr": 0.40, "max_potential": 1.80},
    {"min_w": 15.0, "max_w": 17.99, "base": 1.10, "premium": 0.40, "tdr": 0.50, "max_potential": 2.00},
    {"min_w": 18.0, "max_w": 23.99, "base": 1.10, "premium": 0.40, "tdr": 0.60, "max_potential": 2.10},
    {"min_w": 24.0, "max_w": 29.99, "base": 1.20, "premium": 0.40, "tdr": 0.70, "max_potential": 2.30},
    {"min_w": 30.0, "max_w": 999.0, "base": 1.20, "premium": 0.40, "tdr": 0.80, "max_potential": 2.40},
]

# Industrial zones (MIDC & General Industrial) follow MIDC DCR / UDCPR Chapter 10
INDUSTRIAL_FSI_NORMS: Dict[str, Dict[str, float]] = {
    "MIDC_STANDARD": {"base": 1.00, "premium": 0.25, "tdr": 0.00, "max_potential": 1.25},
    "MIDC_IT_SEZ": {"base": 1.50, "premium": 0.50, "tdr": 1.00, "max_potential": 3.00},
    "LOGISTICS_WAREHOUSE": {"base": 1.00, "premium": 0.20, "tdr": 0.00, "max_potential": 1.20},
}


# ═══════════════════════════════════════════════════════════════════════
# 2. STATUTORY SETBACK MATRIX (UDCPR 2020 TABLE 6-B & CHAPTER 6)
# ═══════════════════════════════════════════════════════════════════════

def get_front_setback_meters(road_width_m: float) -> float:
    """Derive mandatory front setback from road width under UDCPR Table 6-B."""
    if road_width_m < 12.0:
        return 3.0
    elif road_width_m < 18.0:
        return 4.5
    elif road_width_m < 24.0:
        return 6.0
    elif road_width_m < 30.0:
        return 9.0
    else:
        return 12.0


def get_side_rear_setback_meters(building_height_m: float) -> float:
    """
    Derive side and rear marginal distances from building height (UDCPR Clause 6.2).
    Standard rule: Minimum 3.0m for low rise; H/3 or H/5 subject to minimums for high-rise.
    """
    if building_height_m <= 15.0:
        return 3.0
    elif building_height_m <= 24.0:
        return 4.5
    elif building_height_m <= 36.0:
        return 6.0
    else:
        # High-rise structure: Minimum 6.0m to 9.0m for fire tender movement (NBC 2016 Part 4)
        return max(9.0, round(building_height_m / 5.0, 1))


# ═══════════════════════════════════════════════════════════════════════
# 3. REGULATORY REGISTRY CLASS
# ═══════════════════════════════════════════════════════════════════════

class StatutoryDevelopmentRegistry:
    """
    Master statutory repository providing queryable development rules,
    FSI tables, setbacks, coverage constraints, and authority references.
    """

    def __init__(self) -> None:
        self.references = STATUTORY_REFERENCES

    def lookup_fsi_entitlements(
        self,
        authority: PlanningAuthority,
        road_width_m: Optional[float],
        zone: LandUseZone,
        is_it_park: bool = False,
    ) -> FSIEntitlementBreakdown:
        """
        Query FSI entitlements governed by planning authority, road width, and zone.
        Strictly prevents using a single flat FSI.
        """
        effective_w = road_width_m if road_width_m is not None and road_width_m > 0 else DEFAULT_CONSERVATIVE_ROAD_WIDTH_M

        # 1. Special zone: BDP Hill slope -> ZERO FSI
        if zone == LandUseZone.BDP_HILL_SLOPE:
            return FSIEntitlementBreakdown(
                base_fsi=0.0,
                premium_fsi_max=0.0,
                tdr_max=0.0,
                ancillary_fsi_ratio=0.0,
                total_maximum_potential_fsi=0.0,
                governing_road_width_m=effective_w,
                applicable_regulation="PMC Development Plan / BDP Protection Notification",
                is_indicative=False,
                disclaimer="Bio-Diversity Park / Hill-Slope Zone: ALL permanent building FSI is strictly PROHIBITED.",
            )

        # 2. Agricultural / No-Development Zone
        if zone == LandUseZone.AGRICULTURAL_NO_DEV:
            return FSIEntitlementBreakdown(
                base_fsi=0.05,
                premium_fsi_max=0.0,
                tdr_max=0.0,
                ancillary_fsi_ratio=0.0,
                total_maximum_potential_fsi=0.05,
                governing_road_width_m=effective_w,
                applicable_regulation="UDCPR 2020 Chapter 3 Agricultural Zone Norms",
                is_indicative=True,
                disclaimer="Agricultural / Green Zone: Restricted farm building FSI of 0.05 only, subject to NA sanction.",
            )

        # 3. Industrial Zone (MIDC or Municipal)
        if zone in (LandUseZone.INDUSTRIAL_I1, LandUseZone.INDUSTRIAL_I2) or authority == PlanningAuthority.MIDC:
            if is_it_park:
                row = INDUSTRIAL_FSI_NORMS["MIDC_IT_SEZ"]
                regulation = "MIDC Regulations / UDCPR Clause 10.3 (IT/ITES Incentive FSI)"
                ancillary = 0.60
            else:
                row = INDUSTRIAL_FSI_NORMS["MIDC_STANDARD"]
                regulation = "MIDC Regulations / UDCPR Chapter 10 Industrial FSI"
                ancillary = 0.20

            return FSIEntitlementBreakdown(
                base_fsi=row["base"],
                premium_fsi_max=row["premium"],
                tdr_max=row["tdr"],
                ancillary_fsi_ratio=ancillary,
                total_maximum_potential_fsi=row["max_potential"],
                governing_road_width_m=effective_w,
                applicable_regulation=regulation,
                is_indicative=True,
            )

        # 4. Urban Municipal (PMC / PCMC) vs Regional Authority (PMRDA)
        table = UDCPR_TABLE_6A_MUNICIPAL if authority in (PlanningAuthority.PMC, PlanningAuthority.PCMC) else UDCPR_TABLE_6A_REGIONAL
        authority_label = "Municipal Corporations (PMC/PCMC)" if authority in (PlanningAuthority.PMC, PlanningAuthority.PCMC) else "Regional Authority (PMRDA)"

        matched_tier: Optional[Dict[str, float]] = None
        for tier in table:
            if tier["min_w"] <= effective_w <= tier["max_w"]:
                matched_tier = tier
                break

        if not matched_tier:
            matched_tier = table[-1]

        # Commercial zones allow up to 60% ancillary FSI; Residential up to 80%
        ancillary_ratio = 0.60 if zone in (LandUseZone.COMMERCIAL_C1, LandUseZone.COMMERCIAL_C2) else 0.80

        # Special IT Park incentive if on >= 18m road
        if is_it_park and effective_w >= 18.0:
            total_potential = min(4.0, matched_tier["max_potential"] + 0.70)
            reg_note = f"UDCPR 2020 Table 6-A + Clause 10.3 IT Park Incentive ({authority_label})"
        else:
            total_potential = matched_tier["max_potential"]
            reg_note = f"UDCPR 2020 Table 6-A ({authority_label})"

        return FSIEntitlementBreakdown(
            base_fsi=matched_tier["base"],
            premium_fsi_max=matched_tier["premium"],
            tdr_max=matched_tier["tdr"],
            ancillary_fsi_ratio=ancillary_ratio,
            total_maximum_potential_fsi=total_potential,
            governing_road_width_m=effective_w,
            applicable_regulation=reg_note,
            is_indicative=True,
        )

    def lookup_setbacks(
        self,
        road_width_m: Optional[float],
        building_height_m: float = 15.0,
        zone: LandUseZone = LandUseZone.R2_RESIDENTIAL,
    ) -> SetbackRequirements:
        """Derive front, side, and rear setback margins under UDCPR Chapter 6."""
        effective_w = road_width_m if road_width_m is not None and road_width_m > 0 else DEFAULT_CONSERVATIVE_ROAD_WIDTH_M
        front_setback = get_front_setback_meters(effective_w)
        side_rear_margin = get_side_rear_setback_meters(building_height_m)

        # In industrial zones, minimum peripheral green buffer is 4.5m to 6.0m
        if zone in (LandUseZone.INDUSTRIAL_I1, LandUseZone.INDUSTRIAL_I2):
            side_rear_margin = max(4.5, side_rear_margin)

        return SetbackRequirements(
            front_setback_m=front_setback,
            rear_setback_m=side_rear_margin,
            side_setback_1_m=side_rear_margin,
            side_setback_2_m=side_rear_margin,
            governing_height_m=building_height_m,
            rule_description=(
                f"UDCPR Table 6-B Front Setback ({front_setback}m for {effective_w}m road) + "
                f"Clause 6.2 Side/Rear Margins ({side_rear_margin}m for {building_height_m}m height)"
            ),
        )

    def lookup_coverage_norms(
        self,
        zone: LandUseZone,
        plot_area_sqm: float,
    ) -> GroundCoverageNorms:
        """Derive ground coverage and mandatory layout deductions (RG / Amenity space)."""
        # BDP Hill slope
        if zone == LandUseZone.BDP_HILL_SLOPE:
            return GroundCoverageNorms(
                max_permissible_coverage_pct=0.0,
                min_open_space_pct=100.0,
                mandatory_rg_pct=0.0,
                mandatory_amenity_pct=0.0,
                rule_description="BDP Zone: Zero Ground Coverage Permitted",
            )

        # Coverage ceilings by zone
        if zone in (LandUseZone.COMMERCIAL_C1, LandUseZone.COMMERCIAL_C2):
            max_coverage = 50.0
        elif zone in (LandUseZone.INDUSTRIAL_I1, LandUseZone.INDUSTRIAL_I2):
            max_coverage = 55.0
        else:
            # Residential
            max_coverage = 40.0 if plot_area_sqm > 4000.0 else 45.0

        min_open = 100.0 - max_coverage

        # Layout deductions (UDCPR Clause 3.4)
        rg_pct = MANDATORY_RG_OPEN_SPACE_PCT if plot_area_sqm >= 4000.0 else 0.0
        amenity_pct = MANDATORY_AMENITY_SPACE_PCT if plot_area_sqm >= 10000.0 else 0.0

        return GroundCoverageNorms(
            max_permissible_coverage_pct=max_coverage,
            min_open_space_pct=min_open,
            mandatory_rg_pct=rg_pct,
            mandatory_amenity_pct=amenity_pct,
            rule_description=(
                f"UDCPR Clause 6.2 Ground Coverage ({max_coverage}%) + "
                f"Clause 3.4 Open Space (RG: {rg_pct}%, Amenity: {amenity_pct}%)"
            ),
        )

    def lookup_height_restrictions(
        self,
        road_width_m: Optional[float],
        near_airport: bool = False,
        near_defence: bool = False,
    ) -> HeightRestrictionDetails:
        """Derive permissible building height governed by road width, fire norms, and defence/aviation buffers."""
        effective_w = road_width_m if road_width_m is not None and road_width_m > 0 else DEFAULT_CONSERVATIVE_ROAD_WIDTH_M

        # General UDCPR road-width height restriction: Max Height = 1.5 * (Road Width + Front Open Space)
        road_governed_height = round(1.5 * (effective_w + get_front_setback_meters(effective_w)), 1)

        # Strict safety ceilings
        if effective_w < 9.0:
            max_h = min(12.0, road_governed_height)
            fire_tier = "Low-Rise (<12m, G+3 typical)"
        elif effective_w < 12.0:
            max_h = min(15.0, road_governed_height)
            fire_tier = "NBC 2016 Part 4 Medium-Rise (<15m)"
        elif effective_w < 18.0:
            max_h = min(24.0, road_governed_height)
            fire_tier = "High-Rise Tier 1 (15m - 24m, External Fire Staircase Mandatory)"
        elif effective_w < 24.0:
            max_h = min(36.0, road_governed_height)
            fire_tier = "High-Rise Tier 2 (24m - 36m, Dual Fire Lifts & Pressurized Shafts)"
        else:
            # Major arterial: High-rise subject to CFO fire clearance and aviation NOC
            max_h = min(70.0, road_governed_height)
            fire_tier = "Super High-Rise (>36m, Helipad/Refuge Floors per NBC Part 4)"

        governing_reason = f"Road width of {effective_w}m under UDCPR Clause 6.3"

        if near_airport:
            max_h = min(max_h, 30.0)
            governing_reason += " + Civil Aviation Airport Funnel Obstacle Limitation Surface (OLS)"

        if near_defence:
            max_h = min(max_h, 15.0)
            governing_reason += " + Ministry of Defence 500m Security Buffer NOC"

        return HeightRestrictionDetails(
            max_permissible_height_m=max_h,
            governing_reason=governing_reason,
            road_width_governed_limit_m=road_governed_height,
            airport_funnel_noc_required=near_airport,
            defence_clearance_required=near_defence,
            fire_safety_classification=fire_tier,
        )


_registry_instance: Optional[StatutoryDevelopmentRegistry] = None


def get_development_registry() -> StatutoryDevelopmentRegistry:
    """Singleton accessor for StatutoryDevelopmentRegistry."""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = StatutoryDevelopmentRegistry()
    return _registry_instance

