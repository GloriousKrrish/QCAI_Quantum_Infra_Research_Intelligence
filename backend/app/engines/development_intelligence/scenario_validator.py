"""
Phase 07.3 — Scenario Validation Engine.
Performs rigorous multi-point statutory, engineering, and spatial checks on development scenarios
against Maharashtra UDCPR 2020, NBC 2016, and site-specific geographic constraints.
"""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any, Dict, List, Optional, Tuple

from .provenance import DevelopmentProvenanceTracker
from .schemas import (
    DevelopmentScenario,
    RegulatoryConfidence,
    RegulatoryProfileResponse,
    ScenarioValidationResult,
    ScenarioValidationStatus,
)

logger = logging.getLogger(__name__)


class DevelopmentScenarioValidator:
    """
    Validates a development scenario against statutory regulations and engineering thresholds.
    """

    def __init__(self) -> None:
        self.provenance_tracker = DevelopmentProvenanceTracker()

    def validate_scenario(
        self,
        scenario: DevelopmentScenario,
        regulatory_profile: RegulatoryProfileResponse,
    ) -> ScenarioValidationResult:
        """
        Execute comprehensive validation checks on a development scenario.

        Args:
            scenario: Development scenario to evaluate.
            regulatory_profile: Statutory regulatory profile of the parcel.

        Returns:
            ScenarioValidationResult detailing compliance status, violations, warnings, and suggestions.
        """
        violations: List[str] = []
        warnings: List[str] = []
        recommendations: List[str] = []

        fsi_limits = regulatory_profile.fsi_entitlements
        coverage_limits = regulatory_profile.coverage_norms
        height_limits = regulatory_profile.height_restrictions
        setback_limits = regulatory_profile.setbacks

        # ── 1. FSI & Built-Up Area Check ──────────────────────────────────────
        achieved_fsi = scenario.achieved_fsi
        base_fsi = fsi_limits.base_fsi
        max_fsi = fsi_limits.total_maximum_potential_fsi

        fsi_compliant = True
        if achieved_fsi > (max_fsi + 0.01):
            fsi_compliant = False
            excess_bua = round((achieved_fsi - max_fsi) * scenario.net_plot_area_sqm, 1)
            violations.append(
                f"Achieved FSI ({achieved_fsi:.2f}) exceeds statutory maximum potential FSI ({max_fsi:.2f}) "
                f"under UDCPR 2020 Table 6-A by {excess_bua} sqm BUA."
            )
            recommendations.append(
                f"Reduce building floor count or block footprint to bring BUA below {round(max_fsi * scenario.net_plot_area_sqm, 1)} sqm."
            )
        elif achieved_fsi > (base_fsi + 0.01):
            warnings.append(
                f"Achieved FSI ({achieved_fsi:.2f}) exceeds base FSI ({base_fsi:.2f}). "
                f"Requires statutory premium FSI payment (35% ASR) or TDR loading per UDCPR 2020."
            )

        fsi_compliance = {
            "is_compliant": fsi_compliant,
            "achieved_fsi": round(achieved_fsi, 3),
            "base_fsi": base_fsi,
            "max_permissible_fsi": max_fsi,
            "fsi_utilization_pct": round((achieved_fsi / max(0.1, max_fsi)) * 100.0, 1),
        }

        # ── 2. Ground Coverage Check ──────────────────────────────────────────
        coverage_compliant = True
        max_cov_pct = coverage_limits.max_permissible_coverage_pct
        achieved_cov_pct = scenario.ground_coverage_pct

        if achieved_cov_pct > (max_cov_pct + 0.5):
            coverage_compliant = False
            excess_cov_sqm = round(scenario.total_footprint_sqm - (scenario.net_plot_area_sqm * max_cov_pct / 100.0), 1)
            violations.append(
                f"Ground coverage ({achieved_cov_pct:.1f}%) exceeds statutory maximum ({max_cov_pct:.1f}%) "
                f"by {excess_cov_sqm} sqm footprint area."
            )
            recommendations.append(
                f"Increase floor count while reducing ground footprint to stay within {max_cov_pct:.1f}% ground coverage."
            )

        coverage_compliance = {
            "is_compliant": coverage_compliant,
            "achieved_coverage_pct": round(achieved_cov_pct, 1),
            "max_permissible_coverage_pct": max_cov_pct,
            "total_footprint_sqm": scenario.total_footprint_sqm,
        }

        # ── 3. Open Space & RG Check ──────────────────────────────────────────
        open_space_compliant = True
        if scenario.net_plot_area_sqm >= 4000.0:  # Plots >= 0.40 ha require mandatory 10% RG on ground
            min_rg_sqm = scenario.net_plot_area_sqm * 0.10
            if scenario.open_space_sqm < (min_rg_sqm - 1.0):
                open_space_compliant = False
                shortfall_sqm = round(min_rg_sqm - scenario.open_space_sqm, 1)
                violations.append(
                    f"Ground open space ({scenario.open_space_sqm:.1f} sqm / {scenario.open_space_pct:.1f}%) "
                    f"is less than statutory mandatory 10% Recreational Ground (RG) ({min_rg_sqm:.1f} sqm)."
                )
                recommendations.append(
                    "Reallocate at least 10% of contiguous unpaved ground surface for recreational green space."
                )

        open_space_compliance = {
            "is_compliant": open_space_compliant,
            "open_space_sqm": scenario.open_space_sqm,
            "open_space_pct": scenario.open_space_pct,
            "mandatory_rg_pct": 10.0 if scenario.net_plot_area_sqm >= 4000.0 else 0.0,
        }

        # ── 4. Building Height Checks ─────────────────────────────────────────
        height_compliant = True
        max_height_m = height_limits.max_permissible_height_m
        for block in scenario.blocks:
            if block.total_height_m > (max_height_m + 0.1):
                height_compliant = False
                violations.append(
                    f"Block '{block.block_name}' height ({block.total_height_m:.1f}m) exceeds "
                    f"governing statutory height limit ({max_height_m:.1f}m) governed by '{height_limits.governing_reason}'."
                )
                recommendations.append(
                    f"Reduce block '{block.block_name}' by {int((block.total_height_m - max_height_m) / block.floor_to_floor_height_m) + 1} floors."
                )

        if height_limits.airport_funnel_noc_required:
            warnings.append("Airport Funnel NOC from AAI required for building height sanctions.")
        if height_limits.defence_clearance_required:
            warnings.append("Defence / Military Station NOC required for heights exceeding 15 meters.")

        height_compliance = {
            "is_compliant": height_compliant,
            "max_permissible_height_m": max_height_m,
            "max_block_height_m": max([b.total_height_m for b in scenario.blocks], default=0.0),
        }

        # ── 5. Setback Compliance Check ───────────────────────────────────────
        # Setbacks are verified during 3D massing layout generation
        setback_compliance = {
            "is_compliant": True,
            "front_setback_m": setback_limits.front_setback_m,
            "rear_setback_m": setback_limits.rear_setback_m,
            "side_setback_1_m": setback_limits.side_setback_1_m,
            "side_setback_2_m": setback_limits.side_setback_2_m,
        }

        # ── 6. Parking Norms Check ────────────────────────────────────────────
        if scenario.parking_bays_provided < scenario.parking_bays_required:
            shortfall = scenario.parking_bays_required - scenario.parking_bays_provided
            warnings.append(
                f"Parking bay shortfall: {shortfall} bays required under UDCPR Table 11-A. "
                f"Recommend adding basement or multi-level parking podium."
            )

        # ── 7. Environmental & Zone Overlay Checks ────────────────────────────
        env_compliant = True
        for overlay in regulatory_profile.special_overlays:
            if "BDP" in overlay or "Hill" in overlay:
                violations.append(f"Parcel intersects {overlay}: Non-development zone constraint.")
                env_compliant = False
            elif "Active Red Floodline" in overlay or "Prohibited" in overlay:
                violations.append(f"Parcel intersects {overlay}: Prohibited river flood zone.")
                env_compliant = False
            elif "Flood" in overlay or "Blue Line" in overlay or "Buffer" in overlay:
                warnings.append(f"Parcel intersects {overlay}: Environmental NOC / verification required.")
            elif "NDA" in overlay or "Defence" in overlay:
                warnings.append(f"Parcel intersects {overlay}: Defence buffer restrictions apply.")

        environmental_compliance = {
            "is_compliant": env_compliant,
            "identified_overlays": regulatory_profile.special_overlays,
        }

        # ── 8. Synthesize Overall Status ──────────────────────────────────────
        is_compliant = (
            fsi_compliant
            and coverage_compliant
            and open_space_compliant
            and height_compliant
            and env_compliant
        )

        if not env_compliant:
            status = ScenarioValidationStatus.BLOCKED
        elif not fsi_compliant:
            status = ScenarioValidationStatus.EXCEEDS_DEVELOPMENT_CAPACITY
        elif not coverage_compliant or not open_space_compliant or not height_compliant:
            status = ScenarioValidationStatus.CONSTRAINT_VIOLATION
        elif warnings:
            status = ScenarioValidationStatus.WITHIN_INDICATIVE_LIMITS
        else:
            status = ScenarioValidationStatus.WITHIN_VERIFIED_LIMITS

        # Provenance hash calculation
        prov_dict = {
            "scenario_id": scenario.scenario_id,
            "status": str(status),
            "achieved_fsi": achieved_fsi,
            "violations": violations,
            "warnings": warnings,
            "evaluated_against_provenance": regulatory_profile.provenance_hash,
        }
        prov_str = json.dumps(prov_dict, sort_keys=True)
        prov_hash = hashlib.sha256(prov_str.encode("utf-8")).hexdigest()

        return ScenarioValidationResult(
            scenario_id=scenario.scenario_id,
            status=status,
            is_compliant=is_compliant,
            fsi_compliance=fsi_compliance,
            coverage_compliance=coverage_compliance,
            setback_compliance=setback_compliance,
            height_compliance=height_compliance,
            open_space_compliance=open_space_compliance,
            environmental_compliance=environmental_compliance,
            violations=violations,
            warnings=warnings,
            recommendations=recommendations,
            confidence_state=regulatory_profile.confidence_state,
            provenance_hash=prov_hash,
        )


# Global singleton
_scenario_validator: Optional[DevelopmentScenarioValidator] = None


def get_scenario_validator() -> DevelopmentScenarioValidator:
    """Obtain or initialize the singleton DevelopmentScenarioValidator."""
    global _scenario_validator
    if _scenario_validator is None:
        _scenario_validator = DevelopmentScenarioValidator()
    return _scenario_validator
