"""
source_registry.py - Searchable Government & Open-Data Source Registry for Pune.

Maintains canonical definitions and licensing constraints for authoritative planning,
cadastral, infrastructure, and open-data sources across the Pune Metropolitan Region (PMRDA).
"""

from __future__ import annotations

from typing import Dict, List, Optional
from .schemas import (
    DataCategory,
    ExtendedVerificationStatus,
    GeometryTypeEnum,
    SourceRecord,
)

CANONICAL_PUNE_SOURCES: List[SourceRecord] = [
    SourceRecord(
        source_id="SRC_PMRDA_DP_2041",
        publisher="Pune Metropolitan Region Development Authority (PMRDA), Govt of Maharashtra",
        dataset_title="PMRDA Regional Master Plan 2021-2041 & Growth Center Framework",
        official_source_url="https://pmrda.gov.in/development-plan",
        data_category=DataCategory.ADMINISTRATIVE,
        coverage_area="7,256 km² PMRDA Region (814 villages, 2 Municipal Corporations, 3 Cantonments)",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Government Statutory Master Plan (MRTP Act 1966)",
        usage_restrictions="Public planning review and statutory appraisal. Cadastral verification required.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=20,
    ),
    SourceRecord(
        source_id="SRC_PMC_GIS",
        publisher="Pune Municipal Corporation (PMC)",
        dataset_title="PMC Urban Corporation Boundary & Merged Villages Cadastre",
        official_source_url="https://www.pmc.gov.in/",
        data_category=DataCategory.ADMINISTRATIVE,
        coverage_area="Pune City Core and 34 Merged Peripheral Villages (516.18 km²)",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Municipal Open Data & Statutory Boundary",
        usage_restrictions="Property taxation and civic zoning appraisal.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=30,
    ),
    SourceRecord(
        source_id="SRC_PCMC_GIS",
        publisher="Pimpri-Chinchwad Municipal Corporation (PCMC)",
        dataset_title="PCMC Boundary, Industrial Sectors & BRTS Transit Grid",
        official_source_url="https://www.pcmcindia.gov.in/",
        data_category=DataCategory.ADMINISTRATIVE,
        coverage_area="181 km² Twin City Industrial & Residential Jurisdiction",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Municipal Open Data & Statutory Boundary",
        usage_restrictions="Defense circular buffer restrictions apply near Dehu Road & Dighi depots.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=30,
    ),
    SourceRecord(
        source_id="SRC_MAHA_BHULEKH",
        publisher="Revenue & Forest Department, Government of Maharashtra",
        dataset_title="MahaBhulekh Digital Land Records (7/12 & 8A Revenue Cadastre)",
        official_source_url="https://bhulekh.mahabhumi.gov.in/",
        data_category=DataCategory.BUILDINGS_LAND,
        coverage_area="Survey and Gat numbers across all Talukas of Pune District",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Maharashtra Land Revenue Code, 1966",
        usage_restrictions="Textual ownership and area verification. Raw survey vector shapefiles restricted.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=10,
    ),
    SourceRecord(
        source_id="SRC_MAHA_METRO",
        publisher="Maharashtra Metro Rail Corporation Limited (MahaMetro)",
        dataset_title="Pune Metro Rail Lines 1, 2, 3 Alignments & Station GIS",
        official_source_url="https://www.punemetrorail.org/",
        data_category=DataCategory.TRANSPORTATION,
        coverage_area="Lines 1, 2, and Hinjawadi-Shivajinagar Line 3 Corridors (56.4 km)",
        geometry_type=GeometryTypeEnum.LINESTRING,
        native_crs="EPSG:4326",
        license="Public Transit Master Infrastructure Plan",
        usage_restrictions="Transit station coordinates verified; alignment centerlines subject to operational tweaking.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=30,
    ),
    SourceRecord(
        source_id="SRC_MIDC_IND",
        publisher="Maharashtra Industrial Development Corporation (MIDC)",
        dataset_title="MIDC Pune Industrial Estates (Chakan, Bhosari, Talegaon, Ranjangaon)",
        official_source_url="https://www.midcindia.org/",
        data_category=DataCategory.ECONOMIC_INDUSTRIAL,
        coverage_area="Automotive, engineering, and electronics SEZ corridors in Pune District",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Statutory Industrial Development Master Plan",
        usage_restrictions="Industrial zoning and manufacturing activity sanction.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=20,
    ),
    SourceRecord(
        source_id="SRC_MAHA_WRD",
        publisher="Maharashtra Water Resources Department (WRD)",
        dataset_title="Pune River Basin Floodlines (Mula, Mutha, Pawana Blue & Red Lines)",
        official_source_url="https://wrd.maharashtra.gov.in/",
        data_category=DataCategory.ENVIRONMENTAL,
        coverage_area="Mula-Mutha drainage basin, Khadakwasla Dam discharge corridor",
        geometry_type=GeometryTypeEnum.LINESTRING,
        native_crs="EPSG:4326",
        license="Statutory Hydraulic Flood Hazard Delineation",
        usage_restrictions="Blue line (25-year flood) prohibits construction; Red line (100-year flood) restricts activity.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=15,
    ),
    SourceRecord(
        source_id="SRC_OSM_PUNE",
        publisher="OpenStreetMap Foundation (OSMF) & Global Community",
        dataset_title="OpenStreetMap Pune Metropolitan Extract & Overpass API",
        official_source_url="https://www.openstreetmap.org/",
        data_category=DataCategory.BUILDINGS_LAND,
        coverage_area="Pune Metropolitan Region (18.0°-19.2° N, 73.3°-74.5° E)",
        geometry_type=GeometryTypeEnum.MULTIPOLYGON,
        native_crs="EPSG:4326",
        license="Open Data Commons Open Database License (ODbL 1.0)",
        usage_restrictions="Free to copy, distribute, and adapt with mandatory attribution: © OpenStreetMap contributors.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OPEN_DATA,
        is_automated_download_permitted=True,
        rate_limit_per_minute=60,
    ),
    SourceRecord(
        source_id="SRC_BHUVAN_ISRO",
        publisher="National Remote Sensing Centre (NRSC) / ISRO",
        dataset_title="Bhuvan Geospatial Data Portal — Land Use / Land Cover Maharashtra",
        official_source_url="https://bhuvan.nrsc.gov.in/",
        data_category=DataCategory.ENVIRONMENTAL,
        coverage_area="Western Maharashtra / Pune District Land Use Classification",
        geometry_type=GeometryTypeEnum.POLYGON,
        native_crs="EPSG:4326",
        license="Government Open Geospatial Data Access Policy",
        usage_restrictions="Remote sensing analytical use and environmental screening.",
        provenance_tier=ExtendedVerificationStatus.VERIFIED_OFFICIAL,
        is_automated_download_permitted=False,
        rate_limit_per_minute=20,
    ),
    SourceRecord(
        source_id="SRC_USER_IMPORT",
        publisher="Client / Enterprise User GeoJSON Upload",
        dataset_title="User-Uploaded Geodata Submission",
        official_source_url="https://quantum-estate-x.local/upload",
        data_category=DataCategory.BUILDINGS_LAND,
        coverage_area="User-defined spatial geometries",
        geometry_type=GeometryTypeEnum.UNKNOWN,
        native_crs="EPSG:4326",
        license="User Proprietary / Developer Submission",
        usage_restrictions="Title and boundary require ground-truthing survey verification.",
        provenance_tier=ExtendedVerificationStatus.USER_PROVIDED,
        is_automated_download_permitted=False,
        rate_limit_per_minute=120,
    ),
]


class SourceRegistry:
    """Provides lookup, filtering, and registration of authoritative sources."""

    @classmethod
    def get_all_canonical_sources(cls) -> List[SourceRecord]:
        return list(CANONICAL_PUNE_SOURCES)

    @classmethod
    def search_sources(
        cls,
        query: Optional[str] = None,
        category: Optional[DataCategory] = None,
    ) -> List[SourceRecord]:
        results = list(CANONICAL_PUNE_SOURCES)
        if category:
            results = [s for s in results if s.data_category == category]
        if query:
            q_clean = query.strip().lower()
            results = [
                s for s in results
                if q_clean in s.source_id.lower()
                or q_clean in s.publisher.lower()
                or q_clean in s.dataset_title.lower()
                or q_clean in s.coverage_area.lower()
            ]
        return results

    @classmethod
    def get_source_by_id(cls, source_id: str) -> Optional[SourceRecord]:
        for s in CANONICAL_PUNE_SOURCES:
            if s.source_id == source_id:
                return s
        return None
