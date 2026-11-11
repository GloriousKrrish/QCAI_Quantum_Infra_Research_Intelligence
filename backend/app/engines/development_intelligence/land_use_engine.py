"""
Phase 07.1 — Land Use Permissibility & Development Plan Engine.
Evaluates permitted, conditionally permitted, and prohibited uses across statutory zones
under Maharashtra UDCPR 2020 Chapter 3.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional

from .schemas import (
    BuildingTypologyEnum,
    LandUsePermissibilityRecord,
    LandUseZone,
    PermissibilityStatus,
)

logger = logging.getLogger(__name__)


class LandUsePermissibilityEngine:
    """
    Evaluates whether a proposed building typology is statutory permitted,
    conditionally permissible, or prohibited in a designated land-use zone.
    """

    def evaluate_permissibility(
        self,
        zone: LandUseZone,
        road_width_m: float,
        plot_area_sqm: float,
        proposed_built_up_sqm: Optional[float] = None,
    ) -> List[LandUsePermissibilityRecord]:
        """Generate comprehensive permissibility status across all standard typologies."""
        results: List[LandUsePermissibilityRecord] = []

        for typology in BuildingTypologyEnum:
            rec = self._evaluate_single_typology(
                typology=typology,
                zone=zone,
                road_width_m=road_width_m,
                plot_area_sqm=plot_area_sqm,
                proposed_built_up_sqm=proposed_built_up_sqm,
            )
            results.append(rec)

        return results

    def _evaluate_single_typology(
        self,
        typology: BuildingTypologyEnum,
        zone: LandUseZone,
        road_width_m: float,
        plot_area_sqm: float,
        proposed_built_up_sqm: Optional[float] = None,
    ) -> LandUsePermissibilityRecord:
        """Internal evaluator for an individual building typology in a specific zone."""
        conditions: List[str] = []
        requires_ec = False

        if proposed_built_up_sqm and proposed_built_up_sqm >= 20000.0:
            requires_ec = True
            conditions.append(
                "Prior Environmental Clearance (EC) mandatory under EIA Notification 2006 (Built-Up Area >= 20,000 m²)"
            )

        # ── 1. BDP HILL SLOPE ───────────────────────────────────────────
        if zone == LandUseZone.BDP_HILL_SLOPE:
            return LandUsePermissibilityRecord(
                typology=typology,
                status=PermissibilityStatus.PROHIBITED,
                conditions=[
                    "Bio-Diversity Park (BDP) statutory non-development reservation.",
                    "Strict zero-development enforcement per PMC Sanctioned DP.",
                ],
                statutory_clause="PMC DP / UDCPR Clause 3.10 Eco-Sensitive Protection",
                requires_environmental_clearance=False,
            )

        # ── 2. AGRICULTURAL / NO DEVELOPMENT ────────────────────────────
        if zone == LandUseZone.AGRICULTURAL_NO_DEV:
            if typology in (
                BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
                BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
            ):
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.REQUIRES_SPECIAL_SANCTION,
                    conditions=[
                        "Non-Agricultural (NA) conversion permission required from Collector / PMRDA.",
                        "Farm building allowance restricted to FSI 0.05 unless regularized under town planning scheme.",
                    ],
                    statutory_clause="Maharashtra Land Revenue Code 1966 Section 44 / UDCPR Clause 3.1.2",
                    requires_environmental_clearance=requires_ec,
                )
            else:
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PROHIBITED,
                    conditions=[
                        "Commercial and industrial activities prohibited in primary agricultural green zone.",
                        "Requires formal Development Plan zone change notification.",
                    ],
                    statutory_clause="MRTP Act 1966 Section 37 / UDCPR Chapter 3",
                    requires_environmental_clearance=False,
                )

        # ── 3. DEFENCE SPECIAL BUFFER ───────────────────────────────────
        if zone == LandUseZone.DEFENCE_SPECIAL:
            conditions.append("Ministry of Defence / Local Military Authority No-Objection Certificate (NOC) mandatory.")
            conditions.append("Maximum permissible height strictly capped at 15.0m within 500m security buffer.")
            if typology in (
                BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
                BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
            ):
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PROHIBITED,
                    conditions=conditions + ["Heavy industrial and hazardous material handling prohibited near military installations."],
                    statutory_clause="Works of Defence Act 1903 / MoD Security Circular 2016",
                    requires_environmental_clearance=False,
                )
            else:
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED_WITH_CONDITIONS,
                    conditions=conditions,
                    statutory_clause="Works of Defence Act 1903 / MoD Security Circular 2016",
                    requires_environmental_clearance=requires_ec,
                )

        # ── 4. INDUSTRIAL ZONES (I1, I2) ────────────────────────────────
        if zone in (LandUseZone.INDUSTRIAL_I1, LandUseZone.INDUSTRIAL_I2):
            if typology in (
                BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING,
                BuildingTypologyEnum.WAREHOUSE_LOGISTICS,
            ):
                conditions.append("Maharashtra Pollution Control Board (MPCB) Consent to Establish (CTE) mandatory.")
                conditions.append("15m peripheral green belt buffer required for red/orange category industries.")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED,
                    conditions=conditions,
                    statutory_clause="UDCPR Chapter 10 Industrial Development / MIDC Regulations",
                    requires_environmental_clearance=requires_ec,
                )
            elif typology == BuildingTypologyEnum.COMMERCIAL_OFFICE:
                conditions.append("Ancillary commercial / IT permitted up to 20% of built-up area in industrial layout.")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED_WITH_CONDITIONS,
                    conditions=conditions,
                    statutory_clause="UDCPR Clause 10.2 Support Commercial Activities",
                    requires_environmental_clearance=requires_ec,
                )
            else:
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PROHIBITED,
                    conditions=[
                        "Residential and general retail developments prohibited in industrial estate boundaries.",
                        "Only essential staff housing permitted subject to MIDC sanction.",
                    ],
                    statutory_clause="MIDC DCR / UDCPR Chapter 10",
                    requires_environmental_clearance=False,
                )

        # ── 5. COMMERCIAL ZONES (C1, C2) ────────────────────────────────
        if zone in (LandUseZone.COMMERCIAL_C1, LandUseZone.COMMERCIAL_C2):
            if typology in (
                BuildingTypologyEnum.COMMERCIAL_OFFICE,
                BuildingTypologyEnum.RETAIL_COMMERCIAL,
                BuildingTypologyEnum.MIXED_USE_INTEGRATED,
            ):
                if road_width_m < 12.0:
                    conditions.append("Intensive regional commercial requires minimum 12.0m road width under UDCPR Clause 3.3.")
                    status = PermissibilityStatus.PERMITTED_WITH_CONDITIONS
                else:
                    status = PermissibilityStatus.PERMITTED

                conditions.append("Adequate off-street parking conforming to NBC 2016 Part 3 Table 7 mandatory.")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=status,
                    conditions=conditions,
                    statutory_clause="UDCPR Clause 3.3 Commercial Zone Permissible Activities",
                    requires_environmental_clearance=requires_ec,
                )
            elif typology in (
                BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
                BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
            ):
                conditions.append("Residential use permitted on upper floors above commercial ground level.")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED,
                    conditions=conditions,
                    statutory_clause="UDCPR Clause 3.3.2 Residential in Commercial Zone",
                    requires_environmental_clearance=requires_ec,
                )
            else:
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PROHIBITED,
                    conditions=["Heavy manufacturing and hazardous warehousing prohibited in commercial zones."],
                    statutory_clause="UDCPR Clause 3.3",
                    requires_environmental_clearance=False,
                )

        # ── 6. RESIDENTIAL ZONES (R1, R2) ───────────────────────────────
        # Default R1 / R2
        if typology in (
            BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE,
            BuildingTypologyEnum.RESIDENTIAL_PREMIUM,
        ):
            conditions.append("Mandatory 10% Recreational Open Space (RG) for layouts >= 0.40 ha.")
            return LandUsePermissibilityRecord(
                typology=typology,
                status=PermissibilityStatus.PERMITTED,
                conditions=conditions,
                statutory_clause="UDCPR Clause 3.1 / Clause 3.2 Residential Zone Norms",
                requires_environmental_clearance=requires_ec,
            )
        elif typology in (
            BuildingTypologyEnum.COMMERCIAL_OFFICE,
            BuildingTypologyEnum.RETAIL_COMMERCIAL,
            BuildingTypologyEnum.MIXED_USE_INTEGRATED,
        ):
            if road_width_m >= 12.0:
                conditions.append("Commercial activities permitted on roads >= 12.0m width under UDCPR Clause 3.2.3.")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED,
                    conditions=conditions,
                    statutory_clause="UDCPR Clause 3.2.3 Commercial Activities in R2 Zone",
                    requires_environmental_clearance=requires_ec,
                )
            elif road_width_m >= 9.0:
                conditions.append("Only local neighborhood retail shops permitted on ground floor (UDCPR Clause 3.1.1).")
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PERMITTED_WITH_CONDITIONS,
                    conditions=conditions,
                    statutory_clause="UDCPR Clause 3.1.1 Convenience Shopping in R1 Zone",
                    requires_environmental_clearance=requires_ec,
                )
            else:
                return LandUsePermissibilityRecord(
                    typology=typology,
                    status=PermissibilityStatus.PROHIBITED,
                    conditions=["Commercial use prohibited on roads less than 9.0m in pure residential R1 zone."],
                    statutory_clause="UDCPR Clause 3.1",
                    requires_environmental_clearance=False,
                )
        else:
            # Industrial / Logistics
            return LandUsePermissibilityRecord(
                typology=typology,
                status=PermissibilityStatus.PROHIBITED,
                conditions=["Industrial manufacturing and large-scale freight logistics strictly prohibited in residential zones."],
                statutory_clause="UDCPR Clause 3.1 & Clause 3.2 Prohibited Uses",
                requires_environmental_clearance=False,
            )

