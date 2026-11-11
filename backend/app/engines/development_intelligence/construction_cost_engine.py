"""
Phase 07.4 — Modular Construction Cost Estimation Engine.
Executes detailed 20-component cost calculations across 9 building typologies,
utilizing geometric massing parameters from Phase 07.3 and rate database specifications.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional, Tuple

from .config import SQFT_PER_SQM
from .cost_rate_registry import CostRateRegistry, get_cost_rate_registry
from .labour_equipment_engine import LabourEquipmentEngine, get_labour_equipment_engine
from .material_estimator import MaterialQuantityEstimator, get_material_estimator
from .schemas import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    ComponentCostItem,
    CostComponentCategory,
    CostProvenanceTier,
    DevelopmentScenario,
    LabourEquipmentReport,
    MaterialQuantityReport,
)

logger = logging.getLogger(__name__)

# Multipliers for quality specification tiers
QUALITY_TIER_MULTIPLIERS: Dict[str, Dict[str, float]] = {
    "ECONOMY": {
        "finishes": 0.85,
        "mep": 0.90,
        "structural": 0.98,
    },
    "STANDARD": {
        "finishes": 1.00,
        "mep": 1.00,
        "structural": 1.00,
    },
    "LUXURY": {
        "finishes": 1.35,
        "mep": 1.25,
        "structural": 1.08,
    },
}


class ConstructionCostEngine:
    """
    Computes rigorous 20-component preliminary construction cost breakdowns.
    """

    def __init__(
        self,
        rate_registry: Optional[CostRateRegistry] = None,
        material_estimator: Optional[MaterialQuantityEstimator] = None,
        labour_engine: Optional[LabourEquipmentEngine] = None,
    ) -> None:
        self.rate_registry = rate_registry or get_cost_rate_registry()
        self.material_estimator = material_estimator or get_material_estimator()
        self.labour_engine = labour_engine or get_labour_equipment_engine()

    def estimate_scenario_cost(
        self,
        scenario: DevelopmentScenario,
        area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA,
        contingency_pct: float = 5.0,
        gst_rate_pct: float = 18.0,
        custom_rate_overrides: Optional[Dict[str, float]] = None,
        quality_tier: str = "STANDARD",
    ) -> Tuple[
        List[ComponentCostItem],
        float,  # total cost crore
        float,  # blended cost per sqft
        MaterialQuantityReport,
        LabourEquipmentReport,
    ]:
        """
        Evaluate full 20-component cost breakdown, material estimates, and labour mobilization.
        """
        tier = quality_tier.upper() if quality_tier.upper() in QUALITY_TIER_MULTIPLIERS else "STANDARD"
        multipliers = QUALITY_TIER_MULTIPLIERS[tier]

        # 1. Determine basis area
        gross_bua_sqm = scenario.total_bua_sqm
        if area_basis == AreaCalculationBasis.CARPET_AREA:
            # Carpet area derived from scenario block efficiency
            basis_area_sqm = sum(b.net_usable_area_sqm for b in scenario.blocks)
        elif area_basis == AreaCalculationBasis.PLINTH_AREA:
            basis_area_sqm = scenario.total_footprint_sqm
        elif area_basis == AreaCalculationBasis.CHARGEABLE_BUILT_UP_AREA:
            basis_area_sqm = gross_bua_sqm * 1.20  # +20% common / loading
        else:  # GROSS_BUILT_UP_AREA
            basis_area_sqm = gross_bua_sqm

        basis_area_sqm = max(1.0, basis_area_sqm)
        basis_area_sqft = basis_area_sqm * SQFT_PER_SQM

        typology = scenario.typology
        plot_sqm = max(1.0, scenario.gross_plot_area_sqm)
        footprint_sqm = max(1.0, scenario.total_footprint_sqm)
        open_space_sqm = max(0.0, scenario.open_space_sqm)
        num_blocks = max(1, len(scenario.blocks))
        max_floors = max([b.floor_count for b in scenario.blocks], default=1)

        components: List[ComponentCostItem] = []
        subtotal_hard_inr = 0.0

        def get_rate(cat: CostComponentCategory, default_val: float) -> Tuple[float, str, str, CostProvenanceTier, float]:
            rec = self.rate_registry.get_rate_for_category(cat)
            if not rec:
                return default_val, "System Baseline", "2026-01-01", CostProvenanceTier.SYNTHETIC_DEMO, 0.80

            val = rec.rate_value
            # Check user custom overrides
            if custom_rate_overrides and cat.value in custom_rate_overrides:
                val = custom_rate_overrides[cat.value]
                return val, "User Custom Override", "2026-11-09", CostProvenanceTier.USER_OVERRIDE, 1.0

            return val, rec.source_organization, rec.effective_date, rec.provenance_tier, rec.confidence

        # ── 1. Site Preparation ───────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.SITE_PREPARATION, 85.0)
        cost_inr = plot_sqm * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c01_site_prep",
                component_name="Site Preparation & Demarcation",
                category=CostComponentCategory.SITE_PREPARATION,
                quantity=round(plot_sqm, 2),
                unit="sqm",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions=f"Applied over {plot_sqm:,.0f} sqm gross plot area for clearing and peg staking.",
            )
        )

        # ── 2. Excavation and Earthwork ───────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.EXCAVATION_EARTHWORK, 240.0)
        # Footprint * 2.8m average foundation depth in Deccan basalt
        excav_vol_cum = footprint_sqm * 2.8
        cost_inr = excav_vol_cum * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c02_excavation",
                component_name="Excavation & Rock Trenching",
                category=CostComponentCategory.EXCAVATION_EARTHWORK,
                quantity=round(excav_vol_cum, 2),
                unit="cum",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="2.8m average depth under footprint with breaker excavation in basalt formation.",
            )
        )

        # ── 3. Foundation Substructure ────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.FOUNDATION_SUBSTRUCTURE, 6800.0)
        found_conc_cum = footprint_sqm * 0.42
        cost_inr = found_conc_cum * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c03_foundation",
                component_name="Foundation & Raft Substructure Concrete",
                category=CostComponentCategory.FOUNDATION_SUBSTRUCTURE,
                quantity=round(found_conc_cum, 2),
                unit="cum",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="M25/M30 raft and column pedestal concrete with boom pumping.",
            )
        )

        # ── 4. RCC Superstructure ─────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.RCC_SUPERSTRUCTURE, 7600.0)
        # Typology concrete factor
        conc_factor = 0.38 if typology in (BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE, BuildingTypologyEnum.WAREHOUSE_LOGISTICS) else 0.42
        super_conc_cum = basis_area_sqm * conc_factor
        cost_inr = super_conc_cum * rate * multipliers["structural"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c04_rcc_super",
                component_name="RCC Superstructure Columns, Slabs & Beams",
                category=CostComponentCategory.RCC_SUPERSTRUCTURE,
                quantity=round(super_conc_cum, 2),
                unit="cum",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions=f"M35/M40 concrete with {conc_factor} cum/sqm ratio and system formwork.",
            )
        )

        # ── 5. Steel Reinforcement ────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.STRUCTURAL_STEEL_REINFORCEMENT, 68500.0)
        steel_kg_per_sqm = 48.0 if max_floors > 15 else 42.0
        if typology == BuildingTypologyEnum.COMMERCIAL_OFFICE:
            steel_kg_per_sqm = 58.0
        elif typology == BuildingTypologyEnum.WAREHOUSE_LOGISTICS:
            steel_kg_per_sqm = 24.0

        steel_mt = (basis_area_sqm * steel_kg_per_sqm * 1.045) / 1000.0  # +4.5% cutting wastage
        cost_inr = steel_mt * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c05_rebar_steel",
                component_name="TMT Fe-550D Reinforcement Steel",
                category=CostComponentCategory.STRUCTURAL_STEEL_REINFORCEMENT,
                quantity=round(steel_mt, 2),
                unit="MT",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions=f"{steel_kg_per_sqm} kg/sqm design density + 4.5% scrap/lap allowance.",
            )
        )

        # ── 6. Masonry Blockwork ──────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.MASONRY_BLOCKWORK, 720.0)
        masonry_sqm = basis_area_sqm * 1.05
        cost_inr = masonry_sqm * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c06_masonry",
                component_name="AAC Block Masonry & Joint Mortar",
                category=CostComponentCategory.MASONRY_BLOCKWORK,
                quantity=round(masonry_sqm, 2),
                unit="sqm",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="150mm external and 100mm internal AAC blocks with thin-bed polymer adhesive.",
            )
        )

        # ── 7. Roofing & Parapet ──────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.ROOFING_AND_PARAPET, 650.0)
        roof_area_sqm = footprint_sqm * 1.08  # terrace + parapet area
        cost_inr = roof_area_sqm * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c07_roofing",
                component_name="Terrace Screed, Heat Insulation & Parapet",
                category=CostComponentCategory.ROOFING_AND_PARAPET,
                quantity=round(roof_area_sqm, 2),
                unit="sqm",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Weather screed, china mosaic reflective finish, and 1.2m parapet coping.",
            )
        )

        # ── 8. Waterproofing ──────────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.WATERPROOFING, 480.0)
        waterproof_sqm = footprint_sqm + (basis_area_sqm * 0.15)  # foundation + wet areas
        cost_inr = waterproof_sqm * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c08_waterproofing",
                component_name="Membrane & Wet Area Waterproofing",
                category=CostComponentCategory.WATERPROOFING,
                quantity=round(waterproof_sqm, 2),
                unit="sqm",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Elastomeric coatings in toilets, balconies, and basement retaining walls.",
            )
        )

        # ── 9. Doors and Windows ──────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.DOORS_AND_WINDOWS, 4200.0)
        fenestration_sqm = basis_area_sqm * 0.18
        cost_inr = fenestration_sqm * rate * multipliers["finishes"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c09_doors_windows",
                component_name="Architectural Doors & DGU Glazed Windows",
                category=CostComponentCategory.DOORS_AND_WINDOWS,
                quantity=round(fenestration_sqm, 2),
                unit="sqm",
                unit_rate=round(rate * multipliers["finishes"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Aluminum/UPVC double-glazed windows and solid-core engineered flush doors.",
            )
        )

        # ── 10. Flooring & Tiling ─────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.FLOORING_AND_TILING, 1250.0)
        flooring_sqm = basis_area_sqm * 0.88
        cost_inr = flooring_sqm * rate * multipliers["finishes"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c10_flooring",
                component_name="Vitrified Flooring & Wall Dado Tiling",
                category=CostComponentCategory.FLOORING_AND_TILING,
                quantity=round(flooring_sqm, 2),
                unit="sqm",
                unit_rate=round(rate * multipliers["finishes"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="GVT 800x1600mm vitrified tiles with high-strength polymer adhesive bedding.",
            )
        )

        # ── 11. Plastering & Painting ─────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.PLASTERING_AND_PAINTING, 380.0)
        paint_sqm = basis_area_sqm * 2.80
        cost_inr = paint_sqm * rate * multipliers["finishes"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c11_plaster_paint",
                component_name="Internal Gypsum Plaster & Acrylic Paint",
                category=CostComponentCategory.PLASTERING_AND_PAINTING,
                quantity=round(paint_sqm, 2),
                unit="sqm",
                unit_rate=round(rate * multipliers["finishes"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Machine spray gypsum coat and 2 coats premium washable acrylic emulsion.",
            )
        )

        # ── 12. Electrical Systems ────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.ELECTRICAL_SYSTEMS, 260.0)
        cost_inr = basis_area_sqft * rate * multipliers["mep"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c12_electrical",
                component_name="Internal Electrification, FRLS Wiring & DBs",
                category=CostComponentCategory.ELECTRICAL_SYSTEMS,
                quantity=round(basis_area_sqft, 2),
                unit="sqft",
                unit_rate=round(rate * multipliers["mep"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Concealed FRLS copper wiring, modular switchgear, meter panels, and earthing.",
            )
        )

        # ── 13. Plumbing & Sanitary ───────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.PLUMBING_AND_SANITARY, 190.0)
        cost_inr = basis_area_sqft * rate * multipliers["mep"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c13_plumbing",
                component_name="Dual Plumbing Network & Sanitaryware",
                category=CostComponentCategory.PLUMBING_AND_SANITARY,
                quantity=round(basis_area_sqft, 2),
                unit="sqft",
                unit_rate=round(rate * multipliers["mep"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="CPVC/UPVC dual flush water supply, SWR drainage stacks, and water-efficient fixtures.",
            )
        )

        # ── 14. HVAC Systems ──────────────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.HVAC_SYSTEMS, 320.0)
        if typology not in (BuildingTypologyEnum.COMMERCIAL_OFFICE, BuildingTypologyEnum.RETAIL_COMMERCIAL, BuildingTypologyEnum.RESIDENTIAL_PREMIUM):
            rate = 85.0  # Common area ventilation only
        cost_inr = basis_area_sqft * rate * multipliers["mep"]
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c14_hvac",
                component_name="HVAC Plant, VRV / Ventilation Systems",
                category=CostComponentCategory.HVAC_SYSTEMS,
                quantity=round(basis_area_sqft, 2),
                unit="sqft",
                unit_rate=round(rate * multipliers["mep"], 2),
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Variable Refrigerant Volume (VRV) or mechanical ventilation per typology requirement.",
            )
        )

        # ── 15. Fire Fighting & Life Safety ───────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.FIRE_FIGHTING_SAFETY, 130.0)
        cost_inr = basis_area_sqft * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c15_fire_safety",
                component_name="Fire Hydrants, Sprinklers & Detection (NBC Part 4)",
                category=CostComponentCategory.FIRE_FIGHTING_SAFETY,
                quantity=round(basis_area_sqft, 2),
                unit="sqft",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Dedicated fire pump room, automatic ceiling sprinklers, and addressable smoke alarms.",
            )
        )

        # ── 16. Lifts & Vertical Transport ────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.LIFTS_VERTICAL_TRANSPORT, 2200000.0)
        lifts_count = max(1, math.ceil(max_floors / 8) * num_blocks) if max_floors > 3 else 0
        cost_inr = lifts_count * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c16_lifts",
                component_name="High-Speed Passenger & Service Elevators",
                category=CostComponentCategory.LIFTS_VERTICAL_TRANSPORT,
                quantity=float(lifts_count),
                unit="number",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions=f"{lifts_count} gearless elevators (1.75 m/s) with Automatic Rescue Devices.",
            )
        )

        # ── 17. External Development ──────────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.EXTERNAL_DEVELOPMENT, 140.0)
        ext_area_sqft = open_space_sqm * SQFT_PER_SQM
        cost_inr = ext_area_sqft * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c17_ext_dev",
                component_name="Internal Roads, Paving & Perimeter Walls",
                category=CostComponentCategory.EXTERNAL_DEVELOPMENT,
                quantity=round(ext_area_sqft, 2),
                unit="sqft",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Asphalt/trimix internal driveways, perimeter RCC compound wall, and storm drains.",
            )
        )

        # ── 18. Landscaping & Horticulture ────────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.LANDSCAPING_HORTICULTURE, 650.0)
        rg_sqm = scenario.mandatory_rg_provided_sqm
        cost_inr = rg_sqm * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c18_landscaping",
                component_name="Mandatory 10% RG Greenery & Drip Irrigation",
                category=CostComponentCategory.LANDSCAPING_HORTICULTURE,
                quantity=round(rg_sqm, 2),
                unit="sqm",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Lawn turfing, native Pune canopy trees, and automated sub-surface drip network.",
            )
        )

        # ── 19. Site Utilities Infrastructure ─────────────────────────────────
        rate, src, dt, prov, conf = get_rate(CostComponentCategory.SITE_UTILITIES_INFRA, 160.0)
        cost_inr = basis_area_sqft * rate
        subtotal_hard_inr += cost_inr
        components.append(
            ComponentCostItem(
                component_id="c19_site_utilities",
                component_name="MBR Sewage Treatment Plant (STP) & DG Substation",
                category=CostComponentCategory.SITE_UTILITIES_INFRA,
                quantity=round(basis_area_sqft, 2),
                unit="sqft",
                unit_rate=rate,
                estimated_cost_inr=cost_inr,
                estimated_cost_crore=round(cost_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source=src,
                rate_date=dt,
                provenance=prov,
                confidence=conf,
                assumptions="Package MBR STP conforming to MPCB norms and dual-fuel diesel generator yard.",
            )
        )

        # ── 20. Contingency Allowance ─────────────────────────────────────────
        contingency_inr = subtotal_hard_inr * (contingency_pct / 100.0)
        components.append(
            ComponentCostItem(
                component_id="c20_contingency",
                component_name=f"Engineering & Statutory Contingency ({contingency_pct}%)",
                category=CostComponentCategory.CONTINGENCY_ALLOWANCE,
                quantity=contingency_pct,
                unit="pct",
                unit_rate=contingency_pct,
                estimated_cost_inr=contingency_inr,
                estimated_cost_crore=round(contingency_inr / 10_000_000.0, 4),
                percentage_of_total=0.0,
                rate_source="CREDAI-MCHI Risk Buffer",
                rate_date="2026-01-01",
                provenance=CostProvenanceTier.MARKET_BENCHMARK,
                confidence=0.95,
                assumptions=f"{contingency_pct}% risk buffer on direct construction items.",
            )
        )

        total_cost_inr = subtotal_hard_inr + contingency_inr
        total_cost_crore = round(total_cost_inr / 10_000_000.0, 3)

        # Update percentage of total for each component
        for c in components:
            if total_cost_inr > 0:
                c.percentage_of_total = round((c.estimated_cost_inr / total_cost_inr) * 100.0, 2)

        blended_cost_per_sqft = round(total_cost_inr / max(1.0, basis_area_sqft), 2)

        # Compute Material Quantity Report
        mat_report = self.material_estimator.estimate_materials(
            scenario_id=scenario.scenario_id,
            typology=typology,
            basis_area_sqm=basis_area_sqm,
            area_basis=area_basis,
        )

        # Compute Labour & Equipment Report
        duration_m = scenario.estimated_duration_months or 24
        labour_report = self.labour_engine.estimate_labour_and_equipment(
            scenario_id=scenario.scenario_id,
            typology=typology,
            basis_area_sqm=basis_area_sqm,
            duration_months=duration_m,
            max_floors=max_floors,
        )

        return components, total_cost_crore, blended_cost_per_sqft, mat_report, labour_report


# Global singleton
_cost_engine: Optional[ConstructionCostEngine] = None


def get_construction_cost_engine() -> ConstructionCostEngine:
    """Obtain or initialize the singleton ConstructionCostEngine."""
    global _cost_engine
    if _cost_engine is None:
        _cost_engine = ConstructionCostEngine()
    return _cost_engine

