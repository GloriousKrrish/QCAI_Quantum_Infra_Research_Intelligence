"""
Authoritative Area-Level Public Infrastructure Investment Programmes (PMRDA / MIDC Pune Region).

CRITICAL ACCOUNTING SEPARATION:
These records represent macro, area-wide government / MIDC / PMRDA public infrastructure
programmes (e.g., Chakan ₹1,400 Cr programme, Hinjawadi ₹426.54 Cr programme).
They MUST NEVER be added to an individual land parcel's development CAPEX, nor treated as
already-spent capital. Unconfirmed line-item breakdowns are explicitly flagged as unknown.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


AREA_INFRASTRUCTURE_PROGRAMMES: List[Dict[str, Any]] = [
    {
        "programme_id": "PROG-CHAKAN-1400",
        "project_name": "Chakan Industrial Belt Integrated Infrastructure Improvement Programme",
        "micro_market": "Chakan",
        "geographic_coverage": "Chakan-wide Industrial Belt (MIDC Phases I-IV, Chakan-Talegaon & Chakan-Shikrapur Logistics Corridors, Khed Taluka)",
        "linked_parcel_ids": ["PUNE-002"],
        "reported_budget_crore": 1400.0,
        "budget_label": "Approx. ₹1,400 Cr (Proposed Area-Wide Public Programme)",
        "budget_spent_crore": None,
        "budget_spent_status": "UNCONFIRMED / PROPOSED — Must NOT be treated as money already spent",
        "approval_status": "IN_PRINCIPLE_APPROVAL_REPORTED",
        "approval_status_label": "In-Principle Approval (as reported)",
        "announcement_date": "2025-2026 Regional Infrastructure Announcements",
        "source": "Reported Maharashtra State Government / MIDC / PMRDA Area-Level Infrastructure Proposal",
        "scope_components": {
            "roads_and_traffic_improvements": "Arterial freight road widening, bottleneck junction decongestion, and highway connector upgrades across Chakan industrial phases.",
            "stormwater_drainage": "Macro stormwater drainage channels and monsoon run-off mitigation across industrial sectors.",
            "water_supply": "Bulk industrial water supply trunk augmentation and pressurized reservoir distribution.",
            "electricity_infrastructure": "Substation capacity enhancement and high-tension (HT) industrial feeder reliability works.",
            "public_amenities": "Worker transit shelters, LED street lighting, and public utility corridors.",
        },
        "expected_implementation_timeline": "Multi-year phased implementation (indicative 36-48 months post final administrative & financial sanction)",
        "project_wise_allocations": "UNKNOWN / UNCONFIRMED — Component-wise sub-allocations across roads, drainage, water, power, and amenities are not publicly itemized.",
        "is_individual_parcel_capex": False,
        "accounting_rule": "AREA_LEVEL_PUBLIC_CONTEXT_ONLY — Excluded from parcel PUNE-002 acquisition and development CAPEX.",
        "verification_status": "REPORTED_PUBLIC_PROPOSAL",
    },
    {
        "programme_id": "PROG-HINJAWADI-426",
        "project_name": "Hinjawadi IT Park & Maan-Marunji Urban Infrastructure Upgrade Programme",
        "micro_market": "Hinjawadi",
        "geographic_coverage": "Rajiv Gandhi Infotech Park (Phases 1-3), Maan, Marunji & Wakad IT Access Corridor",
        "linked_parcel_ids": ["PUNE-003"],
        "reported_budget_crore": 426.54,
        "budget_label": "₹426.54 Cr (Separate Hinjawadi IT Corridor Public Infrastructure Programme)",
        "budget_spent_crore": None,
        "budget_spent_status": "UNCONFIRMED / PROPOSED — Phased public outlay; NOT added to individual parcel CAPEX",
        "approval_status": "PROPOSED_AREA_UPGRADE_PROGRAMME",
        "approval_status_label": "Separate Area Infrastructure Package (Distinct from Chakan ₹1,400 Cr)",
        "announcement_date": "2025-2026 PMRDA / MIDC Hinjawadi Civic Infrastructure Package",
        "source": "Reported PMRDA / MIDC Hinjawadi Rajiv Gandhi Infotech Park Civic Upgrade Programme",
        "scope_components": {
            "roads_and_traffic_improvements": "IT Park internal arterial resurfacing, Maan-Hinjawadi bottleneck relief, and Pune Metro Line-3 feeder linkages.",
            "stormwater_drainage": "Culvert expansion and monsoon flood mitigation across IT park campuses.",
            "water_supply": "Treated water trunk augmentation and intermediate storage reservoirs.",
            "electricity_infrastructure": "Underground HT cabling and 22kV distribution grid hardening.",
            "public_amenities": "Pedestrian sidewalks, NMT cycle tracks, and commuter bus bays.",
        },
        "expected_implementation_timeline": "Indicative 24-36 months phased execution",
        "project_wise_allocations": "Partial corridor estimates reported; exact parcel-adjacent tender allocation unconfirmed.",
        "is_individual_parcel_capex": False,
        "accounting_rule": "AREA_LEVEL_PUBLIC_CONTEXT_ONLY — Kept completely separate from Chakan ₹1,400 Cr programme and excluded from parcel PUNE-003 CAPEX.",
        "verification_status": "REPORTED_PUBLIC_PROPOSAL",
    },
]


def get_all_area_infrastructure_programmes() -> List[Dict[str, Any]]:
    """Return all area-level public infrastructure investment records."""
    return [dict(p) for p in AREA_INFRASTRUCTURE_PROGRAMMES]


def get_area_programmes_for_parcel(parcel_id: str, parcel_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return area-level public infrastructure programmes relevant to a parcel's micro-market."""
    pid_upper = parcel_id.upper()
    name_lower = (parcel_name or "").lower()
    matched: List[Dict[str, Any]] = []
    for prog in AREA_INFRASTRUCTURE_PROGRAMMES:
        if pid_upper in [p.upper() for p in prog.get("linked_parcel_ids", [])]:
            matched.append(dict(prog))
        elif prog["micro_market"].lower() in name_lower:
            matched.append(dict(prog))
    return matched

