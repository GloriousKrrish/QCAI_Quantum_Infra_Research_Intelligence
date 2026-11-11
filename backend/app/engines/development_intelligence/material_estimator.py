"""
Phase 07.4 — Material Quantity Estimation Engine.
Calculates preliminary engineering planning quantities for core building materials
(concrete, rebar, cement, sand, aggregates, AAC blocks, flooring, paint, waterproofing)
using empirical IS-code coefficients and typology-specific benchmarks.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional

from .schemas import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    MaterialQuantityItem,
    MaterialQuantityReport,
)

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# 1. TYPOLOGY MATERIAL CONSUMPTION COEFFICIENTS (PER SQ.M OF BASIS BUA)
# ═══════════════════════════════════════════════════════════════════════

# Coefficients per square metre of Gross Built-Up Area conforming to CPWD / IS 456
TYPOLOGY_MATERIAL_COEFFICIENTS: Dict[BuildingTypologyEnum, Dict[str, float]] = {
    BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: {
        "concrete_cum_per_sqm": 0.36,        # Monolithic shear wall design (Mivan)
        "steel_kg_per_sqm": 38.0,            # High-efficiency detailing
        "cement_bags_per_sqm": 3.2,
        "sand_cum_per_sqm": 0.22,
        "aggregate_cum_per_sqm": 0.32,
        "aac_blocks_sqm_per_sqm": 0.85,
        "flooring_sqm_per_sqm": 0.82,
        "paint_sqm_per_sqm": 2.40,
        "waterproofing_sqm_per_sqm": 0.25,
    },
    BuildingTypologyEnum.RESIDENTIAL_STANDARD: {
        "concrete_cum_per_sqm": 0.40,        # Standard RCC frame + slab
        "steel_kg_per_sqm": 44.0,            # IS 456:2000 & IS 13920 ductile detailing
        "cement_bags_per_sqm": 3.6,
        "sand_cum_per_sqm": 0.25,
        "aggregate_cum_per_sqm": 0.36,
        "aac_blocks_sqm_per_sqm": 1.10,
        "flooring_sqm_per_sqm": 0.88,
        "paint_sqm_per_sqm": 2.80,
        "waterproofing_sqm_per_sqm": 0.30,
    },
    BuildingTypologyEnum.RESIDENTIAL_PREMIUM: {
        "concrete_cum_per_sqm": 0.46,        # High-rise shear wall + transfer slab
        "steel_kg_per_sqm": 56.0,            # Heavy reinforcement for tall towers
        "cement_bags_per_sqm": 4.2,
        "sand_cum_per_sqm": 0.28,
        "aggregate_cum_per_sqm": 0.40,
        "aac_blocks_sqm_per_sqm": 1.25,
        "flooring_sqm_per_sqm": 0.95,
        "paint_sqm_per_sqm": 3.20,
        "waterproofing_sqm_per_sqm": 0.38,
    },
    BuildingTypologyEnum.COMMERCIAL_OFFICE: {
        "concrete_cum_per_sqm": 0.44,        # Large-span post-tensioned / flat slab
        "steel_kg_per_sqm": 58.0,            # Composite columns and PT tendons
        "cement_bags_per_sqm": 4.0,
        "sand_cum_per_sqm": 0.26,
        "aggregate_cum_per_sqm": 0.38,
        "aac_blocks_sqm_per_sqm": 0.65,      # Mostly dry partition / curtain wall
        "flooring_sqm_per_sqm": 0.90,
        "paint_sqm_per_sqm": 2.20,
        "waterproofing_sqm_per_sqm": 0.32,
    },
    BuildingTypologyEnum.RETAIL_COMMERCIAL: {
        "concrete_cum_per_sqm": 0.48,        # Heavy load retail floors (5 kN/sqm)
        "steel_kg_per_sqm": 62.0,            # Wide-span grid transfer girders
        "cement_bags_per_sqm": 4.4,
        "sand_cum_per_sqm": 0.30,
        "aggregate_cum_per_sqm": 0.42,
        "aac_blocks_sqm_per_sqm": 0.70,
        "flooring_sqm_per_sqm": 0.92,
        "paint_sqm_per_sqm": 2.40,
        "waterproofing_sqm_per_sqm": 0.35,
    },
    BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: {
        "concrete_cum_per_sqm": 0.28,        # Foundation + Heavy duty plinth slab
        "steel_kg_per_sqm": 32.0,            # PEB steel portal + foundation rebar
        "cement_bags_per_sqm": 2.5,
        "sand_cum_per_sqm": 0.18,
        "aggregate_cum_per_sqm": 0.26,
        "aac_blocks_sqm_per_sqm": 0.50,      # Perimeter dwarf wall only
        "flooring_sqm_per_sqm": 0.85,
        "paint_sqm_per_sqm": 1.50,
        "waterproofing_sqm_per_sqm": 0.15,
    },
    BuildingTypologyEnum.WAREHOUSE_LOGISTICS: {
        "concrete_cum_per_sqm": 0.22,        # FM2 high-tolerance floor slab + pedestals
        "steel_kg_per_sqm": 24.0,            # Structural PEB framing + mesh
        "cement_bags_per_sqm": 2.0,
        "sand_cum_per_sqm": 0.14,
        "aggregate_cum_per_sqm": 0.20,
        "aac_blocks_sqm_per_sqm": 0.35,
        "flooring_sqm_per_sqm": 0.92,
        "paint_sqm_per_sqm": 1.20,
        "waterproofing_sqm_per_sqm": 0.12,
    },
    BuildingTypologyEnum.MIXED_USE_INTEGRATED: {
        "concrete_cum_per_sqm": 0.45,        # Transfer slab + dual core towers
        "steel_kg_per_sqm": 54.0,
        "cement_bags_per_sqm": 4.0,
        "sand_cum_per_sqm": 0.27,
        "aggregate_cum_per_sqm": 0.38,
        "aac_blocks_sqm_per_sqm": 0.95,
        "flooring_sqm_per_sqm": 0.89,
        "paint_sqm_per_sqm": 2.60,
        "waterproofing_sqm_per_sqm": 0.34,
    },
    BuildingTypologyEnum.INSTITUTIONAL: {
        "concrete_cum_per_sqm": 0.42,
        "steel_kg_per_sqm": 48.0,
        "cement_bags_per_sqm": 3.8,
        "sand_cum_per_sqm": 0.26,
        "aggregate_cum_per_sqm": 0.36,
        "aac_blocks_sqm_per_sqm": 1.05,
        "flooring_sqm_per_sqm": 0.86,
        "paint_sqm_per_sqm": 2.70,
        "waterproofing_sqm_per_sqm": 0.28,
    },
}

# Empirical standard raw material unit rates (Pune Regional Wholesale Q4-2026)
MATERIAL_UNIT_RATES_INR: Dict[str, float] = {
    "concrete": 5200.0,       # per cum (M25/M30 RMC delivered)
    "steel": 68.50,           # per kg (Fe-550D TMT rebar)
    "cement": 380.0,          # per 50kg bag (OPC 53 / PPC)
    "sand": 1850.0,           # per cum (Manufactured M-Sand)
    "aggregate": 1250.0,      # per cum (20mm / 10mm crushed basalt)
    "aac_blocks": 680.0,      # per sqm (150mm wall equivalent)
    "flooring": 1100.0,       # per sqm (vitrified tiles + adhesive)
    "paint": 180.0,           # per sqm (putty + primer + 2 coats emulsion)
    "waterproofing": 420.0,   # per sqm (elastomeric / APP membrane)
}

# Industry standard construction wastage factors
MATERIAL_WASTAGE_PERCENTAGES: Dict[str, float] = {
    "concrete": 2.5,          # transit mixer / pumping loss
    "steel": 4.5,             # cutting scrap, overlapping lap lengths
    "cement": 5.0,            # mortar / plaster handling loss
    "sand": 6.0,              # handling & batching loss
    "aggregate": 5.0,         # segregation loss
    "aac_blocks": 5.0,        # handling breakage & cut blocks
    "flooring": 8.0,          # corner cuts & pattern matching
    "paint": 10.0,            # roller/spray aerosol loss
    "waterproofing": 5.0,     # side/end lap joint margins
}


# ═══════════════════════════════════════════════════════════════════════
# 2. MATERIAL QUANTITY ESTIMATOR CLASS
# ═══════════════════════════════════════════════════════════════════════

class MaterialQuantityEstimator:
    """
    Computes preliminary planning material quantities and costs for development scenarios.
    """

    def estimate_materials(
        self,
        scenario_id: str,
        typology: BuildingTypologyEnum,
        basis_area_sqm: float,
        area_basis: AreaCalculationBasis = AreaCalculationBasis.GROSS_BUILT_UP_AREA,
        custom_coefficients: Optional[Dict[str, float]] = None,
    ) -> MaterialQuantityReport:
        """
        Calculate material quantity estimates based on typology and basis area.
        """
        # Guard against non-positive area
        safe_area_sqm = max(0.0, float(basis_area_sqm))
        basis_area_sqft = round(safe_area_sqm * 10.7639, 2)

        # Retrieve typology coefficients
        coeffs = dict(
            TYPOLOGY_MATERIAL_COEFFICIENTS.get(
                typology,
                TYPOLOGY_MATERIAL_COEFFICIENTS[BuildingTypologyEnum.RESIDENTIAL_STANDARD],
            )
        )
        if custom_coefficients:
            coeffs.update(custom_coefficients)

        items: List[MaterialQuantityItem] = []
        total_mat_cost_inr = 0.0

        # Helper to compute single material line
        def add_material_item(
            mat_id: str,
            mat_name: str,
            unit: str,
            coeff_key: str,
            coeff_unit: str,
            rate_key: str,
            std_ref: str,
        ) -> float:
            nonlocal total_mat_cost_inr
            c = coeffs.get(coeff_key, 0.0)
            base_q = safe_area_sqm * c
            w_pct = MATERIAL_WASTAGE_PERCENTAGES.get(mat_id, 5.0)
            gross_q = base_q * (1.0 + w_pct / 100.0)
            rate = MATERIAL_UNIT_RATES_INR.get(rate_key, 100.0)
            cost_inr = gross_q * rate
            cost_cr = cost_inr / 10_000_000.0
            total_mat_cost_inr += cost_inr

            items.append(
                MaterialQuantityItem(
                    material_id=mat_id,
                    material_name=mat_name,
                    unit=unit,
                    coefficient=round(c, 4),
                    coefficient_unit=coeff_unit,
                    base_quantity=round(base_q, 2),
                    wastage_pct=w_pct,
                    gross_quantity=round(gross_q, 2),
                    unit_rate_inr=rate,
                    total_material_cost_crore=round(cost_cr, 3),
                    specification_standard=std_ref,
                    source_reference="CPWD / IS 456 Empirical Index 2026",
                    uncertainty_range_pct=10.0,
                )
            )
            return gross_q

        conc_q = add_material_item(
            "concrete", "Ready Mix Concrete (RMC M25/M35)", "cum",
            "concrete_cum_per_sqm", "cum/sqm", "concrete", "IS 456:2000 / IS 10262"
        )
        steel_kg = add_material_item(
            "steel", "TMT Fe-550D Reinforcement Steel", "kg",
            "steel_kg_per_sqm", "kg/sqm", "steel", "IS 1786:2008 Grade Fe 550D"
        )
        cement_q = add_material_item(
            "cement", "Portland Pozzolana Cement (PPC)", "bags",
            "cement_bags_per_sqm", "bags/sqm", "cement", "IS 1489 Part 1"
        )
        sand_q = add_material_item(
            "sand", "Crushed Manufactured Sand (M-Sand)", "cum",
            "sand_cum_per_sqm", "cum/sqm", "sand", "IS 383:2016 Zone II"
        )
        agg_q = add_material_item(
            "aggregate", "Coarse Crushed Basalt Aggregate (10/20mm)", "cum",
            "aggregate_cum_per_sqm", "cum/sqm", "aggregate", "IS 383:2016 Graded"
        )
        aac_q = add_material_item(
            "aac_blocks", "AAC Masonry Blocks (150/200mm)", "sqm",
            "aac_blocks_sqm_per_sqm", "sqm/sqm", "aac_blocks", "IS 2185 Part 3"
        )
        floor_q = add_material_item(
            "flooring", "Vitrified Flooring & Dado Tiles", "sqm",
            "flooring_sqm_per_sqm", "sqm/sqm", "flooring", "IS 15622:2017 Group B1a"
        )
        paint_q = add_material_item(
            "paint", "Internal & External Acrylic Emulsion", "sqm",
            "paint_sqm_per_sqm", "sqm/sqm", "paint", "IS 15489 Low VOC"
        )
        water_q = add_material_item(
            "waterproofing", "Polymer Modified Membrane Waterproofing", "sqm",
            "waterproofing_sqm_per_sqm", "sqm/sqm", "waterproofing", "IS 1346 / IS 3067"
        )

        return MaterialQuantityReport(
            scenario_id=scenario_id,
            area_basis=area_basis,
            basis_area_sqft=basis_area_sqft,
            basis_area_sqm=round(safe_area_sqm, 2),
            concrete_volume_cum=round(conc_q, 1),
            reinforcement_steel_mt=round(steel_kg / 1000.0, 2),
            cement_bags=int(round(cement_q)),
            sand_cum=round(sand_q, 1),
            aggregate_cum=round(agg_q, 1),
            masonry_blocks_sqm=round(aac_q, 1),
            flooring_sqm=round(floor_q, 1),
            paint_area_sqm=round(paint_q, 1),
            waterproofing_sqm=round(water_q, 1),
            items=items,
            total_materials_cost_crore=round(total_mat_cost_inr / 10_000_000.0, 3),
        )


# Global singleton
_material_estimator: Optional[MaterialQuantityEstimator] = None


def get_material_estimator() -> MaterialQuantityEstimator:
    """Obtain or initialize the singleton MaterialQuantityEstimator."""
    global _material_estimator
    if _material_estimator is None:
        _material_estimator = MaterialQuantityEstimator()
    return _material_estimator

