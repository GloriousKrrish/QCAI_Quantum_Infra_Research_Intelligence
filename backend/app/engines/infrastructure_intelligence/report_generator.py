"""
Phase 06 — Infrastructure Intelligence Decision Report Generator.
Synthesizes publication-grade Markdown dossiers containing executive summaries,
multi-modal findings, suitability analysis, data limitations, missing information alarms,
and mandatory human-in-the-loop due diligence checklists.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from typing import Any, Dict, List, Optional

from backend.app.engines.infrastructure_intelligence.schemas import (
    InfrastructureReportResponse,
    InfrastructureSiteEvaluation,
)


class InfrastructureReportGenerator:
    """
    Generates structured, verifiable Markdown reports for institutional investors,
    infrastructure planners, and credit underwriting committees.
    """

    def generate_report(
        self,
        evaluation: InfrastructureSiteEvaluation,
        include_methodology: bool = True,
        include_due_diligence_checklist: bool = True,
    ) -> InfrastructureReportResponse:
        report_id = f"rep_infra_{evaluation.evaluation_id[11:]}"
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        t = evaluation.transportation
        l = evaluation.logistics
        u = evaluation.utilities
        e = evaluation.environmental
        r = evaluation.resilience
        s = evaluation.suitability
        g = evaluation.gaps

        # 1. Executive Summary Synthesis
        exec_summary = (
            f"Infrastructure intelligence assessment for '{evaluation.site_name}' "
            f"({evaluation.lat:.4f}°N, {evaluation.lng:.4f}°E) evaluated for {evaluation.target_use_case.value}. "
            f"Achieved an overall Suitability Score of {s.composite_suitability_score:.1f}/100 ({s.suitability_tier.value}). "
            f"Site features {t.nearest_highway_distance_km:.1f} km highway connection to {t.nearest_highway_name}, "
            f"{t.nearest_metro_distance_km:.1f} km to {t.nearest_metro_station_name}, and {u.nearest_substation_distance_m:.0f}m to "
            f"{u.nearest_substation_name}. Environmental constraint rating is {e.environmental_constraint_score:.1f}/100."
        )

        # 2. Markdown Dossier Construction
        md = []
        md.append(f"# INFRASTRUCTURE INTELLIGENCE DOSSIER")
        md.append(f"## {evaluation.site_name.upper()} — PUNE METROPOLITAN REGION")
        md.append(f"**Target Development Use Case**: `{evaluation.target_use_case.value}`  ")
        md.append(f"**Report ID**: `{report_id}` | **Evaluated At**: `{evaluation.evaluated_at}`  ")
        md.append(f"**Suitability Classification**: **{s.suitability_tier.value}** ({s.composite_suitability_score:.1f} / 100)  ")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 1. EXECUTIVE SUMMARY")
        md.append(exec_summary)
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 2. GEOGRAPHIC & MULTI-MODAL CONNECTIVITY FINDINGS")
        md.append("| Infrastructure Dimension | Metric Value | Analytical Implication |")
        md.append("| :--- | :--- | :--- |")
        md.append(f"| **Nearest National Highway** | {t.nearest_highway_name} ({t.nearest_highway_distance_km:.1f} km) | Primary heavy vehicle freight corridor. |")
        md.append(f"| **Nearest Expressway** | {t.nearest_expressway_name} ({t.nearest_expressway_distance_km:.1f} km) | Access-controlled regional transit axis. |")
        md.append(f"| **Nearest Metro Station** | {t.nearest_metro_station_name} ({t.nearest_metro_distance_km:.1f} km) | Mass workforce public transit accessibility. |")
        md.append(f"| **Nearest Suburban/Rail Hub** | {t.nearest_railway_station_name} ({t.nearest_railway_distance_km:.1f} km) | Intercity rail and freight connectivity. |")
        md.append(f"| **Circuity Factor (C)** | **{t.circuity_factor:.2f}** | {'Optimal direct routing' if t.circuity_factor < 1.30 else 'Moderate detour penalty'}. |")
        md.append(f"| **Road Network Density** | {t.road_density_km_per_sqkm:.3f} km/km² | Local arterial and sub-arterial grid density. |")
        md.append(f"| **Estimated Transit (Free / Peak)** | {t.estimated_transit_time_free_min:.0f} min / {t.estimated_transit_time_peak_min:.0f} min | IRC-106 modeled travel times to city center. |")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 3. INDUSTRIAL & LOGISTICS ECOSYSTEM")
        md.append(f"- **Industrial Accessibility Score**: `{l.industrial_accessibility_score:.1f} / 100`")
        md.append(f"- **Logistics Connectivity Score**: `{l.logistics_connectivity_score:.1f} / 100`")
        md.append(f"- **Warehouse Spatial Suitability**: `{l.warehouse_suitability_score:.1f} / 100`")
        md.append(f"- **Manufacturing Spatial Suitability**: `{l.manufacturing_suitability_score:.1f} / 100`")
        md.append(f"- **Data Center Spatial Suitability**: `{l.data_center_suitability_score:.1f} / 100`")
        md.append(f"- **Nearest Industrial Hub**: `{l.nearest_midc_estate_name}` ({l.nearest_midc_distance_km:.1f} km)")
        md.append(f"- **Nearest IT/ITES SEZ**: `{l.nearest_it_park_name}` ({l.nearest_it_park_distance_km:.1f} km)")
        md.append(f"- **Transport Dependency Notice**: {l.transport_dependency_note}")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 4. UTILITIES & ESSENTIAL INFRASTRUCTURE (PROXIMITY AUDIT)")
        md.append("> [!IMPORTANT]")
        md.append(f"> **STATUTORY NOTICE**: {u.capacity_disclaimer}")
        md.append("")
        md.append(f"- **Nearest Substation**: `{u.nearest_substation_name}` ({u.nearest_substation_distance_m:.0f}m, Voltage: {u.nearest_substation_voltage})")
        md.append(f"- **Nearest Water Treatment Plant**: `{u.nearest_water_treatment_name}` ({u.nearest_water_treatment_distance_m:.0f}m)")
        md.append(f"- **Nearest Sewage Treatment Works**: `{u.nearest_sewage_treatment_name}` ({u.nearest_sewage_treatment_distance_m:.0f}m)")
        md.append(f"- **Nearest SWM Depot**: `{u.nearest_waste_facility_name}` ({u.nearest_waste_facility_distance_m:.0f}m)")
        md.append(f"- **Capacity Status Classification**: `{u.capacity_status.value}`")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 5. ENVIRONMENTAL & NATURAL HAZARD CONSTRAINTS")
        md.append(f"- **Hydrological Proximity**: Nearest river is `{e.nearest_river_name}` ({e.nearest_river_distance_m:.0f}m)")
        md.append(f"- **Blue Flood Line (25-Year HFL)**: `{'PROHIBITED (Within Zone)' if e.in_blue_flood_zone else 'Clear (Outside)'}`")
        md.append(f"- **Red Flood Line (100-Year HFL)**: `{'RESTRICTED (Within Zone)' if e.in_red_flood_zone else 'Clear (Outside)'}`")
        md.append(f"- **Flood Hazard Rating**: **{e.flood_hazard_level}**")
        md.append(f"- **Terrain Profile**: Base Elevation `{e.terrain_elevation_m:.1f}m AMSL`, Slope `{e.terrain_slope_pct:.1f}%` ({e.slope_category})")
        md.append(f"- **Bio-Diversity Park / Hill Reserve**: `{'INTERSECTS BDP (Zero FSI)' if e.is_bdp_or_hill_zone else 'Clear'}`")
        md.append(f"- **Environmental Constraint Score**: `{e.environmental_constraint_score:.1f} / 100`")
        if e.restriction_flags:
            md.append("\n**Specific Restriction Flags**:")
            for flag in e.restriction_flags:
                md.append(f"- ⚠️ {flag}")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 6. NETWORK RESILIENCE & BOTTLENECK PROFILE")
        md.append(f"- **Network Resilience Score**: `{r.resilience_score:.1f} / 100` ({r.redundancy_level})")
        md.append(f"- **Independent Egress Corridors**: `{r.egress_corridors_count}`")
        md.append(f"- **Bottleneck Centrality Index**: `{r.network_bottleneck_index:.3f}`")
        if r.single_points_of_failure_detected:
            md.append("\n**Single Points of Failure (SPOF)**:")
            for spof in r.single_points_of_failure_detected:
                md.append(f"- 🛑 {spof}")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 7. SUITABILITY EVIDENCE DRIVERS")
        md.append("### Positive Value Drivers")
        for pos in s.positive_drivers:
            md.append(f"- ✅ {pos}")
        md.append("")
        md.append("### Negative Value Constraints")
        for neg in s.negative_drivers:
            md.append(f"- ❌ {neg}")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## 8. MISSING DATA ALARMS & DATA DEFICIENCIES")
        for alarm in s.missing_data_alarms + g.data_deficiencies:
            md.append(f"- ⚠️ **Missing Dataset**: {alarm}")
        md.append("")
        md.append(f"> [!NOTE]\n> **DATA LIMITATION**: {g.distinction_note}")
        md.append("")

        if include_due_diligence_checklist:
            md.append("---")
            md.append("")
            md.append("## 9. MANDATORY HUMAN-IN-THE-LOOP DUE DILIGENCE CHECKLIST")
            md.append("Prior to financial commitment, institutional investors must verify:")
            md.append("- [ ] **TILR Mojani Demarcation**: Verify physical boundary coordinates against Taluka Land Records demarcation map.")
            md.append("- [ ] **MSETCL Substation Feeder Sanction**: Obtain certified letter from Executive Engineer confirming available transformer MVA capacity.")
            md.append("- [ ] **PMC / PCMC Water Sanction**: Procure written municipal NOC for bulk drinking water connection.")
            md.append("- [ ] **Irrigation Dept Flood Line Demarcation**: Secure certified survey certificate verifying plinth level relative to Red Flood Line.")
            md.append("- [ ] **MPCB Consent to Establish (CTE)**: File formal CTE application for trade effluent discharge under Water Act 1974.")
            md.append("- [ ] **NHAI / PWD Access Permission**: Secure statutory highway access curb-cut NOC.")
            md.append("")

        if include_methodology:
            md.append("---")
            md.append("")
            md.append("## 10. SCIENTIFIC COMPUTATION METHODOLOGY")
            md.append("1. **Geodetic Projections**: WGS-84 coordinates transformed to UTM Zone 43N (EPSG:32643) for planar metric precision.")
            md.append("2. **Network Topology**: Dijkstra shortest-path evaluation over PMR multi-modal road and transit graph with IRC-106 operating speed benchmarks.")
            md.append("3. **Circuity Analysis**: Geometric ratio of network travel distance to spherical Haversine distance ($C \\ge 1.0$).")
            md.append("4. **Multi-Criteria Suitability**: Weighted linear summation across normalized orthogonal infrastructure dimensions with hard constraint clamping.")
            md.append("")

        md.append("---")
        md.append("")
        md.append("## 11. AUDIT & REPRODUCIBILITY SIGNATURE")
        md.append(f"- **Provenance Hash**: `{evaluation.provenance_hash}`")
        integrity_hash = hashlib.sha256("\n".join(md).encode("utf-8")).hexdigest()
        md.append(f"- **Dossier Integrity Signature**: `{integrity_hash}`")

        content = "\n".join(md)

        return InfrastructureReportResponse(
            report_id=report_id,
            evaluation_id=evaluation.evaluation_id,
            site_name=evaluation.site_name,
            markdown_content=content,
            executive_summary=exec_summary,
            integrity_hash=integrity_hash,
            generated_at=now_str,
        )
