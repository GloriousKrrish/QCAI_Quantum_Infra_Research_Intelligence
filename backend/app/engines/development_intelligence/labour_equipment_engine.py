"""
Phase 07.4 — Labour and Equipment Estimation Engine.
Models workforce manday productivity, supervisory staffing, and equipment mobilization
(tower cranes, concrete pumps, excavators, builder hoists) for development scenarios.
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional

from .schemas import (
    AreaCalculationBasis,
    BuildingTypologyEnum,
    LabourEquipmentItem,
    LabourEquipmentReport,
)

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# 1. LABOUR PRODUCTIVITY CONSTANTS (MANDAYS PER 100 SQ.M BUA)
# ═══════════════════════════════════════════════════════════════════════

# Sourced from CPWD Analysis of Rates & National Skill Development Corporation (NSDC)
TYPOLOGY_LABOUR_NORMS: Dict[BuildingTypologyEnum, Dict[str, float]] = {
    BuildingTypologyEnum.RESIDENTIAL_AFFORDABLE: {
        "skilled_mandays_per_100sqm": 75.0,
        "unskilled_mandays_per_100sqm": 90.0,
    },
    BuildingTypologyEnum.RESIDENTIAL_STANDARD: {
        "skilled_mandays_per_100sqm": 85.0,
        "unskilled_mandays_per_100sqm": 105.0,
    },
    BuildingTypologyEnum.RESIDENTIAL_PREMIUM: {
        "skilled_mandays_per_100sqm": 110.0,
        "unskilled_mandays_per_100sqm": 130.0,
    },
    BuildingTypologyEnum.COMMERCIAL_OFFICE: {
        "skilled_mandays_per_100sqm": 95.0,
        "unskilled_mandays_per_100sqm": 115.0,
    },
    BuildingTypologyEnum.RETAIL_COMMERCIAL: {
        "skilled_mandays_per_100sqm": 100.0,
        "unskilled_mandays_per_100sqm": 120.0,
    },
    BuildingTypologyEnum.INDUSTRIAL_MANUFACTURING: {
        "skilled_mandays_per_100sqm": 45.0,
        "unskilled_mandays_per_100sqm": 55.0,
    },
    BuildingTypologyEnum.WAREHOUSE_LOGISTICS: {
        "skilled_mandays_per_100sqm": 35.0,
        "unskilled_mandays_per_100sqm": 45.0,
    },
    BuildingTypologyEnum.MIXED_USE_INTEGRATED: {
        "skilled_mandays_per_100sqm": 95.0,
        "unskilled_mandays_per_100sqm": 115.0,
    },
    BuildingTypologyEnum.INSTITUTIONAL: {
        "skilled_mandays_per_100sqm": 80.0,
        "unskilled_mandays_per_100sqm": 95.0,
    },
}

# Standard daily wage rates in Pune Metropolitan Region (Q4-2026 Maharashtra Minimum Wages + Market Premium)
DAILY_WAGE_INR: Dict[str, float] = {
    "skilled": 950.0,        # Bar bender, mason, carpenter, electrician, plumber
    "unskilled": 650.0,      # Material handler, excavation helper, concrete placing
    "supervisor_monthly": 45000.0,  # Site civil engineer / safety officer monthly CTC
}


# ═══════════════════════════════════════════════════════════════════════
# 2. LABOUR AND EQUIPMENT ENGINE CLASS
# ═══════════════════════════════════════════════════════════════════════

class LabourEquipmentEngine:
    """
    Synthesizes manpower and equipment requirements based on development scenario scope.
    """

    def estimate_labour_and_equipment(
        self,
        scenario_id: str,
        typology: BuildingTypologyEnum,
        basis_area_sqm: float,
        duration_months: int = 24,
        max_floors: int = 15,
    ) -> LabourEquipmentReport:
        """
        Estimate workforce mandays and equipment fleet mobilization costs.
        """
        safe_area = max(0.0, float(basis_area_sqm))
        months = max(1, duration_months)

        norms = TYPOLOGY_LABOUR_NORMS.get(
            typology,
            TYPOLOGY_LABOUR_NORMS[BuildingTypologyEnum.RESIDENTIAL_STANDARD],
        )

        area_hundreds = safe_area / 100.0
        skilled_mandays = int(round(area_hundreds * norms["skilled_mandays_per_100sqm"]))
        unskilled_mandays = int(round(area_hundreds * norms["unskilled_mandays_per_100sqm"]))

        # Supervisory team (1 engineer per 5,000 sqm or minimum 2 engineers)
        eng_count = max(2, math.ceil(safe_area / 5000.0))
        supervisory_manmonths = eng_count * months

        items: List[LabourEquipmentItem] = []

        # 1. Skilled Labour
        skilled_cost_inr = skilled_mandays * DAILY_WAGE_INR["skilled"]
        items.append(
            LabourEquipmentItem(
                trade_or_equipment="Skilled Trades (Masons, Barbenders, Shuttering, MEP)",
                category="LABOUR",
                unit="mandays",
                quantity=float(skilled_mandays),
                daily_or_monthly_rate_inr=DAILY_WAGE_INR["skilled"],
                total_cost_inr=skilled_cost_inr,
                total_cost_crore=round(skilled_cost_inr / 10_000_000.0, 3),
                productivity_basis=f"{norms['skilled_mandays_per_100sqm']} mandays / 100 sqm",
                source="Pune Regional Construction Wage Schedule 2026",
            )
        )

        # 2. Unskilled Labour
        unskilled_cost_inr = unskilled_mandays * DAILY_WAGE_INR["unskilled"]
        items.append(
            LabourEquipmentItem(
                trade_or_equipment="Unskilled Labour (Handling, Earthwork, Curing, Logistics)",
                category="LABOUR",
                unit="mandays",
                quantity=float(unskilled_mandays),
                daily_or_monthly_rate_inr=DAILY_WAGE_INR["unskilled"],
                total_cost_inr=unskilled_cost_inr,
                total_cost_crore=round(unskilled_cost_inr / 10_000_000.0, 3),
                productivity_basis=f"{norms['unskilled_mandays_per_100sqm']} mandays / 100 sqm",
                source="Maharashtra Minimum Wages + Market Allowance Q4-2026",
            )
        )

        # 3. Supervision & Engineering Staff
        super_cost_inr = supervisory_manmonths * DAILY_WAGE_INR["supervisor_monthly"]
        items.append(
            LabourEquipmentItem(
                trade_or_equipment=f"Site Engineering & Supervision ({eng_count} Engineers)",
                category="SUPERVISION",
                unit="months",
                quantity=float(supervisory_manmonths),
                daily_or_monthly_rate_inr=DAILY_WAGE_INR["supervisor_monthly"],
                total_cost_inr=super_cost_inr,
                total_cost_crore=round(super_cost_inr / 10_000_000.0, 3),
                productivity_basis="1 engineer per 5,000 sqm active development area",
                source="CREDAI-MCHI Technical Staff Standard",
            )
        )

        total_labour_cr = (skilled_cost_inr + unskilled_cost_inr + super_cost_inr) / 10_000_000.0

        # 4. Equipment Fleet Mobilization & Rental
        total_equip_inr = 0.0

        # Tower Cranes (required if floors > 10)
        if max_floors > 10:
            crane_count = max(1, math.ceil(safe_area / 20000.0))
            crane_rate_m = 320000.0  # Monthly rental inc. operator
            crane_cost = crane_count * crane_rate_m * (months * 0.75)
            total_equip_inr += crane_cost
            items.append(
                LabourEquipmentItem(
                    trade_or_equipment=f"Tower Cranes (5-Ton Tip, {crane_count} units)",
                    category="EQUIPMENT",
                    unit="months",
                    quantity=round(crane_count * (months * 0.75), 1),
                    daily_or_monthly_rate_inr=crane_rate_m,
                    total_cost_inr=crane_cost,
                    total_cost_crore=round(crane_cost / 10_000_000.0, 3),
                    productivity_basis="Active during structural shell erection",
                    source="OEM Equipment Rental Schedule 2026",
                )
            )

        # Concrete Pumps & Boom Placers
        pump_days = max(15, int(safe_area * 0.40 / 80.0))  # approx 80 cum per pour shift
        pump_rate_shift = 18000.0
        pump_cost = pump_days * pump_rate_shift
        total_equip_inr += pump_cost
        items.append(
            LabourEquipmentItem(
                trade_or_equipment="Stationary & Boom Concrete Placing Pumps",
                category="EQUIPMENT",
                unit="shifts",
                quantity=float(pump_days),
                daily_or_monthly_rate_inr=pump_rate_shift,
                total_cost_inr=pump_cost,
                total_cost_crore=round(pump_cost / 10_000_000.0, 3),
                productivity_basis="80 cum per concrete pour shift",
                source="RMC Association Western India Index",
            )
        )

        # Excavators & Earthmoving Fleet
        excav_hours = max(50, int(safe_area * 0.35 / 15.0))
        excav_rate_hr = 1600.0
        excav_cost = excav_hours * excav_rate_hr
        total_equip_inr += excav_cost
        items.append(
            LabourEquipmentItem(
                trade_or_equipment="Hydraulic Excavators (20-Ton Class with Rock Breakers)",
                category="EQUIPMENT",
                unit="hours",
                quantity=float(excav_hours),
                daily_or_monthly_rate_inr=excav_rate_hr,
                total_cost_inr=excav_cost,
                total_cost_crore=round(excav_cost / 10_000_000.0, 3),
                productivity_basis="Basalt excavation & foundation trenching",
                source="Maharashtra Earthmovers Association 2026",
            )
        )

        # Builder Passenger Hoists
        hoist_count = max(1, math.ceil(safe_area / 15000.0))
        hoist_rate_m = 95000.0
        hoist_cost = hoist_count * hoist_rate_m * (months * 0.7)
        total_equip_inr += hoist_cost
        items.append(
            LabourEquipmentItem(
                trade_or_equipment=f"Twin-Cage Builder Material & Passenger Hoists ({hoist_count} units)",
                category="EQUIPMENT",
                unit="months",
                quantity=round(hoist_count * (months * 0.7), 1),
                daily_or_monthly_rate_inr=hoist_rate_m,
                total_cost_inr=hoist_cost,
                total_cost_crore=round(hoist_cost / 10_000_000.0, 3),
                productivity_basis="Vertical material logistics during structural & finishing phases",
                source="OEM Hoist Rental Benchmark",
            )
        )

        # Peak Daily Workforce
        working_days = months * 25
        peak_workforce = int(math.ceil((skilled_mandays + unskilled_mandays) / max(1, working_days) * 1.4))

        return LabourEquipmentReport(
            scenario_id=scenario_id,
            skilled_labour_mandays=skilled_mandays,
            unskilled_labour_mandays=unskilled_mandays,
            supervisory_manmonths=supervisory_manmonths,
            total_labour_cost_crore=round(total_labour_cr, 3),
            equipment_cost_crore=round(total_equip_inr / 10_000_000.0, 3),
            items=items,
            peak_workers_count=peak_workforce,
            assumptions=[
                f"Project duration basis: {months} months across {working_days} working days.",
                "Labour wage basis reflects Maharashtra Minimum Wages + Pune skilled market premium.",
                f"Estimated peak daily workforce: ~{peak_workforce} personnel on site.",
            ],
        )


# Global singleton
_labour_engine: Optional[LabourEquipmentEngine] = None


def get_labour_equipment_engine() -> LabourEquipmentEngine:
    """Obtain or initialize the singleton LabourEquipmentEngine."""
    global _labour_engine
    if _labour_engine is None:
        _labour_engine = LabourEquipmentEngine()
    return _labour_engine

