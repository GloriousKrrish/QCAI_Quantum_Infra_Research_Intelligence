"""
Phase 07.1 — Master Regulatory Intelligence Engine.
Integrates statutory development registries, zoning determinations, road-width constraints,
and FSI potential into a comprehensive, auditable regulatory profile for any Pune parcel.
"""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .config import (
    DEFAULT_CONSERVATIVE_ROAD_WIDTH_M,
    SQFT_PER_ACRE,
    SQFT_PER_SQM,
    STATUTORY_REFERENCES,
)
from .development_registry import StatutoryDevelopmentRegistry, get_development_registry
from .schemas import (
    FSIEntitlementBreakdown,
    GroundCoverageNorms,
    HeightRestrictionDetails,
    LandUseZone,
    PlanningAuthority,
    RegulatoryConfidence,
    RegulatoryProfileResponse,
    SetbackRequirements,
)
from .zoning_engine import ZoningIntelligenceEngine

logger = logging.getLogger(__name__)


class DevelopmentRegulatoryEngine:
    """
    Main regulatory assessment engine for development rights and building controls.
    Ensures zero artificial FSI fabrication and full transparency of assumptions.
    """

    def __init__(
        self,
        registry: Optional[StatutoryDevelopmentRegistry] = None,
        zoning_engine: Optional[ZoningIntelligenceEngine] = None,
    ) -> None:
        self.registry = registry or get_development_registry()
        self.zoning_engine = zoning_engine or ZoningIntelligenceEngine()

    def generate_regulatory_profile(
        self,
        parcel_id: str,
        parcel_name: str,
        lat: float,
        lng: float,
        road_width_m: Optional[float] = None,
        plot_area_sqm: float = 4000.0,
        proposed_height_m: float = 15.0,
        is_it_park: bool = False,
        near_airport: bool = False,
        near_defence: bool = False,
        zone_hint: Optional[str] = None,
    ) -> RegulatoryProfileResponse:
        """
        Synthesize complete statutory regulatory profile for a given parcel location.
        """
        # 1. Determine Zoning & Planning Authority
        zoning_res = self.zoning_engine.identify_zoning(
            parcel_id=parcel_id,
            lat=lat,
            lng=lng,
            road_width_m=road_width_m or DEFAULT_CONSERVATIVE_ROAD_WIDTH_M,
            plot_area_sqm=plot_area_sqm,
            zone_hint=zone_hint,
        )

        authority = zoning_res.planning_authority
        zone = zoning_res.identified_zone

        # 2. Road width handling & warnings
        disclaimers: List[str] = []
        is_road_width_unverified = False

        if road_width_m is None or road_width_m <= 0:
            effective_road_w = DEFAULT_CONSERVATIVE_ROAD_WIDTH_M
            is_road_width_unverified = True
            disclaimers.append(
                f"NOTICE: Abutting road width is unverified. Applied conservative baseline of {DEFAULT_CONSERVATIVE_ROAD_WIDTH_M}m. "
                "Cadastral survey / municipal road line certificate required to confirm actual FSI tier under UDCPR Table 6-A."
            )
            confidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE
        else:
            effective_road_w = road_width_m
            confidence = RegulatoryConfidence.VERIFIED_OFFICIAL if zoning_res.confidence_state == RegulatoryConfidence.VERIFIED_OFFICIAL else RegulatoryConfidence.ESTIMATED_STATUTORY_RULE

        # 3. FSI Entitlements
        fsi_entitlements = self.registry.lookup_fsi_entitlements(
            authority=authority,
            road_width_m=effective_road_w,
            zone=zone,
            is_it_park=is_it_park,
        )

        # 4. Setback Requirements
        setbacks = self.registry.lookup_setbacks(
            road_width_m=effective_road_w,
            building_height_m=proposed_height_m,
            zone=zone,
        )

        # 5. Ground Coverage Norms
        coverage_norms = self.registry.lookup_coverage_norms(
            zone=zone,
            plot_area_sqm=plot_area_sqm,
        )

        # 6. Height Restrictions
        # If NDA defence zone detected in zoning, enforce near_defence flag
        if zone == LandUseZone.DEFENCE_SPECIAL:
            near_defence = True

        height_restrictions = self.registry.lookup_height_restrictions(
            road_width_m=effective_road_w,
            near_airport=near_airport,
            near_defence=near_defence,
        )

        # 7. Disclaimers & Regulatory Notices
        disclaimers.append(
            "Regulatory parameters reflect Maharashtra UDCPR 2020 and applicable Municipal Development Plans. "
            "They do not constitute a sanctioned Building Permission, Commencement Certificate (CC), or certified architectural plan."
        )
        if zone == LandUseZone.BDP_HILL_SLOPE:
            disclaimers.append(
                "CRITICAL FATAL DEFECT: Property lies in designated Bio-Diversity Park (BDP). Permanent residential or commercial construction is prohibited."
            )

        # 8. Cryptographic Provenance Hash
        now_iso = datetime.now(timezone.utc).isoformat()
        hash_seed = (
            f"{parcel_id}:{lat}:{lng}:{authority.value}:{zone.value}:{effective_road_w}:"
            f"{fsi_entitlements.total_maximum_potential_fsi}:{setbacks.front_setback_m}:{now_iso}"
        )
        prov_hash = "sha256:" + hashlib.sha256(hash_seed.encode("utf-8")).hexdigest()

        return RegulatoryProfileResponse(
            parcel_id=parcel_id,
            parcel_name=parcel_name,
            planning_authority=authority,
            identified_zone=zone,
            fsi_entitlements=fsi_entitlements,
            setbacks=setbacks,
            coverage_norms=coverage_norms,
            height_restrictions=height_restrictions,
            special_overlays=zoning_res.special_overlay_restrictions,
            statutory_disclaimers=disclaimers,
            confidence_state=confidence,
            evaluated_at=now_iso,
            provenance_hash=prov_hash,
        )


_regulatory_engine_instance: Optional[DevelopmentRegulatoryEngine] = None


def get_regulatory_engine() -> DevelopmentRegulatoryEngine:
    """Singleton accessor for DevelopmentRegulatoryEngine."""
    global _regulatory_engine_instance
    if _regulatory_engine_instance is None:
        _regulatory_engine_instance = DevelopmentRegulatoryEngine()
    return _regulatory_engine_instance

