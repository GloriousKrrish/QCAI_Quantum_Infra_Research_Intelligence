"""
Phase 07.4 — Construction Cost Rate Registry & Assumptions Database.
Maintains authoritative and configurable construction unit rates for Pune Metropolitan Region,
referencing Maharashtra PWD SSR (2024-2026), CPWD, and CREDAI-MCHI Pune market indices.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Union

from .schemas import (
    BuildingTypologyEnum,
    CostComponentCategory,
    CostProvenanceTier,
    ConstructionRateRecord,
    TaxTreatment,
)

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# 1. CANONICAL RATE DATABASE FOR PUNE METROPOLITAN REGION (Q4-2026)
# ═══════════════════════════════════════════════════════════════════════

DEFAULT_RATE_RECORDS: List[ConstructionRateRecord] = [
    # 1. Site Preparation
    ConstructionRateRecord(
        rate_id="rate_site_prep_01",
        item_name="Site Clearance, Grading & Demarcation",
        category=CostComponentCategory.SITE_PREPARATION,
        unit="sqm",
        rate_value=85.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 1.04",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.95,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Includes clearing shrubs, topsoil scraping (up to 150mm), and surveyor grid staking.",
    ),
    # 2. Excavation & Earthwork
    ConstructionRateRecord(
        rate_id="rate_excavation_01",
        item_name="Bulk Excavation in Hard Murrum / Weathered Basalt",
        category=CostComponentCategory.EXCAVATION_EARTHWORK,
        unit="cum",
        rate_value=240.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 2.12",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.92,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Deccan basalt formation standard excavation with hydraulic breakers and 5km disposal.",
    ),
    # 3. Foundation & Substructure
    ConstructionRateRecord(
        rate_id="rate_foundation_rcc_01",
        item_name="Raft / Isolated Footing Concrete (M25/M30)",
        category=CostComponentCategory.FOUNDATION_SUBSTRUCTURE,
        unit="cum",
        rate_value=6800.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 5.08",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.90,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Ready Mix Concrete (RMC) with transit mixer and mobile boom pump placing.",
    ),
    # 4. RCC Superstructure
    ConstructionRateRecord(
        rate_id="rate_rcc_super_01",
        item_name="RCC Superstructure Columns, Shear Walls & Beams (M35/M40)",
        category=CostComponentCategory.RCC_SUPERSTRUCTURE,
        unit="cum",
        rate_value=7600.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 6.02",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.90,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Includes system shuttering / Aluform monolithic framework and concrete testing.",
    ),
    # 5. Steel Reinforcement
    ConstructionRateRecord(
        rate_id="rate_steel_rebar_01",
        item_name="TMT Fe-550D Reinforcement Steel (Supplied, Cut, Bent & Tied)",
        category=CostComponentCategory.STRUCTURAL_STEEL_REINFORCEMENT,
        unit="MT",
        rate_value=68500.0,
        currency="INR",
        geographic_applicability="Pune Industrial Corridor",
        source_organization="CREDAI-MCHI Pune",
        source_document="Pune Regional Commodity Index Q4-2026",
        effective_date="2026-10-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.94,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Primary steel makers (Tata Tiscon / JSW Neosteel / SAIL) Fe-550D high-ductility rebar.",
    ),
    # 6. Masonry & Blockwork
    ConstructionRateRecord(
        rate_id="rate_aac_masonry_01",
        item_name="AAC Block Masonry (150mm/200mm) with Polymer Thin-Bed Mortar",
        category=CostComponentCategory.MASONRY_BLOCKWORK,
        unit="sqm",
        rate_value=720.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI Pune",
        source_document="Pune Standard Specifications 2026",
        effective_date="2026-06-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Grade-1 Autoclaved Aerated Concrete blocks conforming to IS 2185 Part 3.",
    ),
    # 7. Roofing & Parapet
    ConstructionRateRecord(
        rate_id="rate_roofing_01",
        item_name="Terrace Insulation Screed, China Mosaic & Parapet Coping",
        category=CostComponentCategory.ROOFING_AND_PARAPET,
        unit="sqm",
        rate_value=650.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 14.15",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.85,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Solar reflective broken white glazed tile mosaic over screed slope for heat reduction.",
    ),
    # 8. Waterproofing
    ConstructionRateRecord(
        rate_id="rate_waterproofing_01",
        item_name="Basement Retaining Wall & Wet Area Membrane Waterproofing",
        category=CostComponentCategory.WATERPROOFING,
        unit="sqm",
        rate_value=480.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI-MCHI Pune",
        source_document="Waterproofing Specialists Benchmark 2026",
        effective_date="2026-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.90,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Polyurethane elastomeric liquid coating or SBS bituminous modified torch-on membrane.",
    ),
    # 9. Doors & Windows
    ConstructionRateRecord(
        rate_id="rate_doors_windows_01",
        item_name="Powder Coated Aluminum / UPVC Windows with DGU Glass & Flush Doors",
        category=CostComponentCategory.DOORS_AND_WINDOWS,
        unit="sqm",
        rate_value=4200.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI-MCHI Pune",
        source_document="Pune Finishes Schedule Q4-2026",
        effective_date="2026-09-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Double-glazed hermetically sealed glass with high-grade architectural aluminum sections.",
    ),
    # 10. Flooring & Tiling
    ConstructionRateRecord(
        rate_id="rate_flooring_01",
        item_name="Glazed Vitrified Tile (GVT) 800x1600mm with Tile Adhesive",
        category=CostComponentCategory.FLOORING_AND_TILING,
        unit="sqm",
        rate_value=1250.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI-MCHI Pune",
        source_document="Pune Finishes Schedule Q4-2026",
        effective_date="2026-09-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.90,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="High-traffic anti-skid vitrified flooring with epoxy grout jointing.",
    ),
    # 11. Plastering & Painting
    ConstructionRateRecord(
        rate_id="rate_plaster_paint_01",
        item_name="Gypsum Internal Plaster & Low-VOC Premium Acrylic Emulsion",
        category=CostComponentCategory.PLASTERING_AND_PAINTING,
        unit="sqm",
        rate_value=380.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Item 11.02",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.90,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Machine spray gypsum coat internally and weather-shield silicon texture externally.",
    ),
    # 12. Electrical Systems
    ConstructionRateRecord(
        rate_id="rate_electrical_01",
        item_name="Complete Electrification (Conduits, FRLS Wiring, DBs & Modular Switches)",
        category=CostComponentCategory.ELECTRICAL_SYSTEMS,
        unit="sqft",
        rate_value=260.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI Pune",
        source_document="MEP Engineering Cost Schedule 2026",
        effective_date="2026-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Concealed copper FRLS wiring with Schneider/Legrand modular switches and meter panels.",
    ),
    # 13. Plumbing & Sanitary
    ConstructionRateRecord(
        rate_id="rate_plumbing_01",
        item_name="Dual Plumbing System (CPVC/UPVC Lines, Fixtures & Soil Stacks)",
        category=CostComponentCategory.PLUMBING_AND_SANITARY,
        unit="sqft",
        rate_value=190.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI Pune",
        source_document="MEP Engineering Cost Schedule 2026",
        effective_date="2026-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Conforms to NBC Part 9 and IS 1172 with dual flush water-saving fixtures.",
    ),
    # 14. HVAC Systems
    ConstructionRateRecord(
        rate_id="rate_hvac_01",
        item_name="Centralized VRV / Chilled Water HVAC with Ducting & VAV Boxes",
        category=CostComponentCategory.HVAC_SYSTEMS,
        unit="sqft",
        rate_value=320.0,
        currency="INR",
        geographic_applicability="Pune IT/Commercial Hubs",
        source_organization="ASHRAE Western India",
        source_document="Commercial MEP Cost Monitor 2026",
        effective_date="2026-06-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.85,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Variable Refrigerant Volume (VRV) / Chiller plant for commercial & high-end layouts.",
    ),
    # 15. Fire Fighting & Life Safety
    ConstructionRateRecord(
        rate_id="rate_fire_safety_01",
        item_name="Fire Sprinklers, Hydrants, Smoke Alarms & PA System (NBC Part 4)",
        category=CostComponentCategory.FIRE_FIGHTING_SAFETY,
        unit="sqft",
        rate_value=130.0,
        currency="INR",
        geographic_applicability="Maharashtra Urban Limits",
        source_organization="Maharashtra Fire Services",
        source_document="Building Safety Directive 2025",
        effective_date="2025-01-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.92,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Complete wet riser system, yard hydrants, and optical smoke beam detectors.",
    ),
    # 16. Lifts & Vertical Transport
    ConstructionRateRecord(
        rate_id="rate_lifts_01",
        item_name="High-Speed Gearless Passenger Elevators (1.75 - 2.5 m/s, ARD Equipped)",
        category=CostComponentCategory.LIFTS_VERTICAL_TRANSPORT,
        unit="number",
        rate_value=2200000.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI Pune",
        source_document="OEM Lift Manufacturers Price Index 2026",
        effective_date="2026-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.92,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Otis / Schindler / Kone 13-passenger automated rescue device (ARD) elevators.",
    ),
    # 17. External Development
    ConstructionRateRecord(
        rate_id="rate_ext_dev_01",
        item_name="Internal Asphalt/Concrete Driveways, Storm Drains & Perimeter Wall",
        category=CostComponentCategory.EXTERNAL_DEVELOPMENT,
        unit="sqft",
        rate_value=140.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="Maharashtra PWD",
        source_document="PWD SSR 2024-2026 Roads Division",
        effective_date="2024-04-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Heavy-duty internal roads, RCC covered storm drains, and security boom barriers.",
    ),
    # 18. Landscaping & Horticulture
    ConstructionRateRecord(
        rate_id="rate_landscaping_01",
        item_name="10% RG Open Greenery, Automated Drip Irrigation & Native Trees",
        category=CostComponentCategory.LANDSCAPING_HORTICULTURE,
        unit="sqm",
        rate_value=650.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="PMRDA Horticulture Dept",
        source_document="PMRDA Green Infrastructure Guidelines 2025",
        effective_date="2025-05-01",
        provenance_tier=CostProvenanceTier.OFFICIAL_PWD_SSR,
        confidence=0.86,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Native drought-resistant plantation, lawn turfing, and automated drip networks.",
    ),
    # 19. Site Utilities Infrastructure
    ConstructionRateRecord(
        rate_id="rate_site_utilities_01",
        item_name="Packaged MBR Sewage Treatment Plant (STP) & Dual DG Power Backup Yard",
        category=CostComponentCategory.SITE_UTILITIES_INFRA,
        unit="sqft",
        rate_value=160.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="MPCB / MSEDCL",
        source_document="Environmental Norms & Electrical Substation DCR 2025",
        effective_date="2025-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.88,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Membrane Bio-Reactor (MBR) STP achieving BOD < 10 mg/l for toilet flushing reuse.",
    ),
    # 20. Contingency Allowance
    ConstructionRateRecord(
        rate_id="rate_contingency_01",
        item_name="Project Statutory & Unforeseen Engineering Contingency",
        category=CostComponentCategory.CONTINGENCY_ALLOWANCE,
        unit="pct",
        rate_value=5.0,
        currency="INR",
        geographic_applicability="Pune Metropolitan Region",
        source_organization="CREDAI-MCHI Standard Practice",
        source_document="Project Management Risk Guidelines 2026",
        effective_date="2026-01-01",
        provenance_tier=CostProvenanceTier.MARKET_BENCHMARK,
        confidence=0.95,
        tax_treatment=TaxTreatment.EXCLUSIVE_OF_GST,
        notes="Standard 5% buffer on hard construction costs for unforeseen site subsurface conditions.",
    ),
]


# ═══════════════════════════════════════════════════════════════════════
# 2. COST RATE REGISTRY SERVICE
# ═══════════════════════════════════════════════════════════════════════

class CostRateRegistry:
    """Centralized registry for construction unit rates, assumptions, and provenance."""

    def __init__(self) -> None:
        self._rates: Dict[str, ConstructionRateRecord] = {
            r.rate_id: r for r in DEFAULT_RATE_RECORDS
        }

    def get_rate(self, rate_id: str) -> Optional[ConstructionRateRecord]:
        """Retrieve rate by unique ID."""
        return self._rates.get(rate_id)

    def get_rate_for_category(
        self,
        category: CostComponentCategory,
    ) -> Optional[ConstructionRateRecord]:
        """Find the active rate record for a cost component category."""
        for r in self._rates.values():
            if r.category == category:
                return r
        return None

    def list_all_rates(self) -> List[ConstructionRateRecord]:
        """Return all registered unit rates."""
        return list(self._rates.values())

    def register_user_rate(self, rate: ConstructionRateRecord) -> None:
        """Register or override a rate with a user-provided or contractor quotation rate."""
        rate.provenance_tier = CostProvenanceTier.USER_OVERRIDE
        self._rates[rate.rate_id] = rate
        logger.info(f"Registered user rate override: {rate.rate_id} ({rate.item_name}) = {rate.rate_value} {rate.unit}")

    def create_rate_snapshot(self) -> Dict[str, Any]:
        """Generate a reproducible snapshot of all active rates for provenance audit."""
        return {
            "snapshot_version": "1.0",
            "rates_count": len(self._rates),
            "rates": [r.model_dump() for r in self._rates.values()],
        }


# Global singleton
_rate_registry: Optional[CostRateRegistry] = None


def get_cost_rate_registry() -> CostRateRegistry:
    """Obtain or initialize the singleton CostRateRegistry."""
    global _rate_registry
    if _rate_registry is None:
        _rate_registry = CostRateRegistry()
    return _rate_registry

