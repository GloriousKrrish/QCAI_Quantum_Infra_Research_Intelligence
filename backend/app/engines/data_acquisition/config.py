"""
Configuration settings for the Phase 05.9 Data Acquisition and Storage Engine.
"""

from __future__ import annotations

import os
from typing import List, Set

# Base storage path for SQLite database and uploaded geographic assets
PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(os.path.dirname(PACKAGE_DIR))
STORAGE_DIR = os.path.join(APP_DIR, "data", "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

SQLITE_DB_PATH: str = os.getenv(
    "QEX_GEOSPATIAL_DB_PATH",
    os.path.join(STORAGE_DIR, "quantum_estate_x.db"),
)

# Upload and Download security constraints
MAX_UPLOAD_SIZE_BYTES: int = 25 * 1024 * 1024  # 25 MB max per file
MAX_DOWNLOAD_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB max per remote URL
DEFAULT_REQUEST_TIMEOUT_SECONDS: float = 12.0
MAX_DOWNLOAD_RETRIES: int = 3

# Permitted file extensions
ALLOWED_EXTENSIONS: Set[str] = {
    ".geojson",
    ".json",
    ".csv",
    ".kml",
    ".zip",  # Zipped Shapefile
    ".shp",
    ".gpkg",
}

# SSRF Protection: blocked IP ranges and private address spaces
BLOCKED_HOSTS: Set[str] = {
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "169.254.169.254",  # AWS/Cloud metadata service
    "::1",
}

# Pune Metropolitan Region (PMRDA) Geographic Envelope Bounds
PMRDA_BOUNDS = {
    "min_lat": 18.0000,
    "max_lat": 19.2000,
    "min_lng": 73.3000,
    "max_lng": 74.5000,
}

# Default Coordinate Reference Systems
DEFAULT_GEOGRAPHIC_CRS: str = "EPSG:4326"
DEFAULT_PROJECTED_CRS: str = "EPSG:32643"  # UTM Zone 43N
