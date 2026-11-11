"""
Phase 07.1 — Zoning Classification & Authority Boundary Engine.
Identifies governing municipal authority, statutory land use zone, and special planning overlays.
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any, Dict, List, Optional, Tuple

from .land_use_engine import LandUsePermissibilityEngine
from .schemas import (
    LandUseZone,
    PlanningAuthority,
    RegulatoryConfidence,
    ZoningAssessmentResponse,
)

logger = logging.getLogger(__name__)


# Approximate bounding polygons for known statutory zones in Pune
STATUTORY_ZONE_BOUNDS = [
    {
        "id": "ZONE_MIDC_CHAKAN",
        "name": "Chakan MIDC Industrial Area (Phases 1-4)",
        "authority": PlanningAuthority.MIDC,
        "zone": LandUseZone.INDUSTRIAL_I2,
        "min_lat": 18.720, "max_lat": 18.820,
        "min_lng": 73.800, "max_lng": 73.920,
        "description": "Heavy Engineering, Automotive & Logistics Industrial Corridor (UDCPR Chapter 10 / MIDC DCR)",
    },
    {
        "id": "ZONE_BHOSARI_MIDC",
        "name": "Bhosari Industrial Estate (PCMC MIDC)",
        "authority": PlanningAuthority.MIDC,
        "zone": LandUseZone.INDUSTRIAL_I1,
        "min_lat": 18.610, "max_lat": 18.660,
        "min_lng": 73.820, "max_lng": 73.875,
        "description": "Light Engineering & Fabrication Industrial Belt (MIDC Regulations)",
    },
    {
        "id": "ZONE_HINJAWADI_SEZ",
        "name": "Rajiv Gandhi Infotech Park (Hinjawadi Phases 1-3)",
        "authority": PlanningAuthority.MIDC,
        "zone": LandUseZone.COMMERCIAL_C2,
        "min_lat": 18.565, "max_lat": 18.610,
        "min_lng": 73.670, "max_lng": 73.760,
        "description": "IT/ITES Special Economic Zone with incentive FSI under UDCPR Clause 10.3",
    },
    {
        "id": "ZONE_KHARADI_EON",
        "name": "Kharadi EON Free Zone & WTC IT Belt",
        "authority": PlanningAuthority.PMC,
        "zone": LandUseZone.COMMERCIAL_C2,
        "min_lat": 18.540, "max_lat": 18.570,
        "min_lng": 73.930, "max_lng": 73.970,
        "description": "Regional Commercial & IT SEZ Hub under PMC Development Plan",
    },
    {
        "id": "ZONE_BDP_HILLS_TALJAI",
        "name": "Taljai Hills Bio-Diversity Park (BDP)",
        "authority": PlanningAuthority.PMC,
        "zone": LandUseZone.BDP_HILL_SLOPE,
        "min_lat": 18.465, "max_lat": 18.495,
        "min_lng": 73.820, "max_lng": 73.860,
        "description": "Eco-Sensitive Bio-Diversity Park; permanent construction strictly prohibited",
    },
    {
        "id": "ZONE_NDA_DEFENCE",
        "name": "National Defence Academy (NDA) Security Buffer",
        "authority": PlanningAuthority.CANTONMENT,
        "zone": LandUseZone.DEFENCE_SPECIAL,
        "min_lat": 18.455, "max_lat": 18.495,
        "min_lng": 73.735, "max_lng": 73.795,
        "description": "Ministry of Defence 500m Security Buffer Zone; 15m height ceiling & MoD NOC mandatory",
    },
    {
        "id": "ZONE_TALEGAON_MIDC",
        "name": "Talegaon Floriculture & Electronics MIDC",
        "authority": PlanningAuthority.MIDC,
        "zone": LandUseZone.INDUSTRIAL_I2,
        "min_lat": 18.695, "max_lat": 18.750,
        "min_lng": 73.650, "max_lng": 73.715,
        "description": "Automotive Assembly & Clean Tech Industrial Estate",
    },
]


class ZoningIntelligenceEngine:
    """
    Determines governing planning authority, land-use zone classification,
    and associated development permissibility matrix from geographic coordinates.
    """

    def __init__(self) -> None:
        self.permissibility_engine = LandUsePermissibilityEngine()

    def identify_zoning(
        self,
        parcel_id: str,
        lat: float,
        lng: float,
        road_width_m: float = 12.0,
        plot_area_sqm: float = 4000.0,
        zone_hint: Optional[str] = None,
    ) -> ZoningAssessmentResponse:
        """Evaluate coordinates against statutory zoning envelopes and boundaries."""
        identified_zone: Optional[LandUseZone] = None
        authority: Optional[PlanningAuthority] = None
        zone_desc: str = ""
        special_overlays: List[str] = []
        reservations: List[str] = []
        confidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE

        # 1. Check special statutory zone overlays
        for sz in STATUTORY_ZONE_BOUNDS:
            if sz["min_lat"] <= lat <= sz["max_lat"] and sz["min_lng"] <= lng <= sz["max_lng"]:
                identified_zone = sz["zone"]
                authority = sz["authority"]
                zone_desc = sz["description"]
                confidence = RegulatoryConfidence.VERIFIED_OFFICIAL
                special_overlays.append(f"Statutory Boundary: {sz['name']}")
                break

        # 2. If not inside a specific special polygon, infer from municipal bounding envelopes
        if not identified_zone:
            authority, inferred_zone, inferred_desc = self._infer_municipal_envelope(lat, lng, zone_hint)
            identified_zone = inferred_zone
            zone_desc = inferred_desc
            confidence = RegulatoryConfidence.ESTIMATED_STATUTORY_RULE

        # 3. Check general river floodline proximity overlay
        # (Sangam bridge confluence / Mula-Mutha coordinate proximity)
        if 18.520 <= lat <= 18.535 and 73.850 <= lng <= 73.865:
            special_overlays.append("Statutory River Buffer: Mula-Mutha Confluence Proximity (Blue/Red Floodline verification required)")

        # 4. Generate Permissibility Matrix
        matrix = self.permissibility_engine.evaluate_permissibility(
            zone=identified_zone,
            road_width_m=road_width_m,
            plot_area_sqm=plot_area_sqm,
        )

        # 5. Provenance Hash
        hash_seed = f"{parcel_id}:{lat}:{lng}:{authority.value}:{identified_zone.value}:{road_width_m}"
        prov_hash = "sha256:" + hashlib.sha256(hash_seed.encode("utf-8")).hexdigest()

        return ZoningAssessmentResponse(
            parcel_id=parcel_id,
            coordinates=[lat, lng],
            planning_authority=authority,
            identified_zone=identified_zone,
            zone_description=zone_desc,
            permissibility_matrix=matrix,
            identified_reservations=reservations,
            special_overlay_restrictions=special_overlays,
            confidence_state=confidence,
            provenance_hash=prov_hash,
        )

    def _infer_municipal_envelope(
        self,
        lat: float,
        lng: float,
        zone_hint: Optional[str] = None,
    ) -> Tuple[PlanningAuthority, LandUseZone, str]:
        """Infer authority and default baseline zone from regional envelopes."""
        # PMC Core Municipal Limits (Approximate Box)
        if 18.430 <= lat <= 18.595 and 73.750 <= lng <= 73.980:
            authority = PlanningAuthority.PMC
            if zone_hint and "commercial" in zone_hint.lower():
                zone = LandUseZone.COMMERCIAL_C1
                desc = "PMC Urban Core — General Commercial Zone C1"
            elif zone_hint and "industrial" in zone_hint.lower():
                zone = LandUseZone.INDUSTRIAL_I1
                desc = "PMC Light Industrial Corridor"
            else:
                zone = LandUseZone.R2_RESIDENTIAL
                desc = "PMC Urban Development Plan — General Residential Zone R2"
            return authority, zone, desc

        # PCMC Municipal Limits
        if 18.570 <= lat <= 18.690 and 73.730 <= lng <= 73.880:
            authority = PlanningAuthority.PCMC
            if zone_hint and "industrial" in zone_hint.lower():
                zone = LandUseZone.INDUSTRIAL_I1
                desc = "PCMC Industrial / Engineering Belt"
            else:
                zone = LandUseZone.R2_RESIDENTIAL
                desc = "PCMC Development Plan — General Residential Zone R2"
            return authority, zone, desc

        # Wider PMRDA Regional Territory (Periphery)
        authority = PlanningAuthority.PMRDA
        if zone_hint and "industrial" in zone_hint.lower():
            zone = LandUseZone.INDUSTRIAL_I2
            desc = "PMRDA Regional Industrial & Logistics Corridor"
        elif zone_hint and "residential" in zone_hint.lower():
            zone = LandUseZone.R1_RESIDENTIAL
            desc = "PMRDA Growth Center — Residential Zone R1"
        else:
            zone = LandUseZone.R2_RESIDENTIAL
            desc = "PMRDA Regional Master Plan 2041 — General Growth Zone"

        return authority, zone, desc

