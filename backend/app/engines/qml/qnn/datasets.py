"""
datasets.py - Dataset Library & Provenance Engine for Quantum Neural Networks.

Provenance Classification:
  - SYNTHETIC: Mathematically generated datasets for algorithmic validation.
  - USER_PROVIDED: Uploaded or dynamically provided user data.
  - VERIFIED_OPEN_DATA: Rigorously sourced from open public APIs/geospatial datasets.
  - VERIFIED_OFFICIAL: Government/official registry verified records.
  - UNVERIFIED: Sourced without independent cryptographic or authority verification.

Supports:
  1. Moons (Binary Classification, SYNTHETIC)
  2. Circles (Binary Classification, SYNTHETIC)
  3. Multiclass Blobs (Multiclass Classification C=3, SYNTHETIC)
  4. Non-linear Sine (Continuous 1D Regression, SYNTHETIC)
  5. Multi-feature Surface (Continuous 2D/3D Regression, SYNTHETIC)
  6. Pune Land Suitability (Binary Classification, SYNTHETIC - Inspired by Pune Municipal GIS)
  7. Infrastructure Risk Multiclass (3-Class Hazard Classification, SYNTHETIC - Hydro-seismic simulation)
  8. Commercial Property Valuation (Continuous Real Estate Price Index Regression, SYNTHETIC)
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple, Optional, Any, List
import numpy as np
from sklearn.datasets import make_moons, make_circles, make_blobs
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler


@dataclass
class QNNDataset:
    """Dataset container with strict provenance disclosure."""
    name: str
    task_type: str  # 'binary_classification', 'multiclass_classification', 'regression'
    provenance: str  # 'SYNTHETIC', 'USER_PROVIDED', 'VERIFIED_OPEN_DATA', 'VERIFIED_OFFICIAL'
    num_samples: int
    num_features: int
    num_classes: int
    feature_names: List[str]
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    description: str


class QNNDatasetLibrary:
    """
    Factory providing standardized, reproducible datasets for QNN training and benchmarking.
    """

    @classmethod
    def load_dataset(
        cls,
        name: str,
        n_samples: int = 120,
        noise: float = 0.1,
        test_size: float = 0.25,
        seed: int = 42,
    ) -> QNNDataset:
        """Loads and splits the designated dataset."""
        key = name.lower().strip()
        rng = np.random.RandomState(seed)

        if key in ("moons", "two_moons"):
            X, y = make_moons(n_samples=n_samples, noise=noise, random_state=seed)
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=test_size, random_state=seed)
            return QNNDataset(
                name="moons",
                task_type="binary_classification",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=2,
                num_classes=2,
                feature_names=["Feature_1", "Feature_2"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic interleaved crescent moons non-linear binary classification.",
            )

        elif key in ("circles", "concentric_circles"):
            X, y = make_circles(n_samples=n_samples, noise=noise, factor=0.5, random_state=seed)
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=test_size, random_state=seed)
            return QNNDataset(
                name="circles",
                task_type="binary_classification",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=2,
                num_classes=2,
                feature_names=["Feature_1", "Feature_2"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Concentric circles non-linearly separable binary classification.",
            )

        elif key in ("multiclass_blobs", "blobs", "multiclass"):
            # 3-class Gaussian clusters
            X, y = make_blobs(n_samples=n_samples, centers=3, n_features=3, cluster_std=1.2, random_state=seed)
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=test_size, random_state=seed)
            return QNNDataset(
                name="multiclass_blobs",
                task_type="multiclass_classification",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=3,
                num_classes=3,
                feature_names=["Spatial_X", "Spatial_Y", "Spatial_Z"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic 3-class clustered multi-class classification benchmark.",
            )

        elif key in ("nonlinear_sine", "sine_regression", "1d_sine"):
            # Non-linear 1D sinusoidal regression: y = sin(2*pi*x) + noise
            x_raw = rng.uniform(0.0, 1.0, size=(n_samples, 1))
            y_raw = np.sin(2.0 * np.pi * x_raw[:, 0]) + rng.normal(0.0, noise, size=n_samples)
            # Map input to [0, pi] for angle encoding
            X_scaled = x_raw * np.pi
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y_raw, test_size=test_size, random_state=seed)
            return QNNDataset(
                name="nonlinear_sine",
                task_type="regression",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=1,
                num_classes=1,
                feature_names=["Phase_Angle"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic non-linear sinusoidal 1D curve regression task.",
            )

        elif key in ("pune_land_suitability", "land_suitability"):
            # Domain binary classification
            # Features: [Slope_Deg, Metro_Dist_km, Flood_Risk_Index, Road_Width_m]
            slope = rng.uniform(0.0, 25.0, size=n_samples)
            metro_dist = rng.uniform(0.2, 15.0, size=n_samples)
            flood_risk = rng.uniform(0.0, 1.0, size=n_samples)
            road_width = rng.uniform(6.0, 45.0, size=n_samples)

            # Ground truth suitability heuristic (1 = Highly Suitable, 0 = Low Suitability)
            suitability_score = (
                (25.0 - slope) / 25.0 * 0.3
                + (15.0 - metro_dist) / 15.0 * 0.3
                + (1.0 - flood_risk) * 0.25
                + (road_width / 45.0) * 0.15
                + rng.normal(0, noise, size=n_samples)
            )
            y = (suitability_score >= 0.55).astype(int)

            X_raw = np.column_stack([slope, metro_dist, flood_risk, road_width])
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X_raw)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=test_size, random_state=seed)

            return QNNDataset(
                name="pune_land_suitability",
                task_type="binary_classification",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=4,
                num_classes=2,
                feature_names=["Slope_Deg", "Metro_Distance_km", "Flood_Hazard_Index", "Road_Width_m"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic land parcel development suitability model inspired by Pune municipal GIS parameters.",
            )

        elif key in ("infrastructure_risk_multiclass", "infra_risk"):
            # Domain 3-class classification: 0 = Low, 1 = Moderate, 2 = Critical
            flood_ret = rng.uniform(5.0, 100.0, size=n_samples)
            pga_seismic = rng.uniform(0.05, 0.40, size=n_samples)
            asset_age = rng.uniform(1.0, 60.0, size=n_samples)
            drainage_cap = rng.uniform(10.0, 100.0, size=n_samples)

            hazard_index = (
                (100.0 - flood_ret) / 100.0 * 0.35
                + (pga_seismic / 0.40) * 0.30
                + (asset_age / 60.0) * 0.20
                + (100.0 - drainage_cap) / 100.0 * 0.15
                + rng.normal(0, noise, size=n_samples)
            )

            y = np.zeros(n_samples, dtype=int)
            y[hazard_index >= 0.45] = 1
            y[hazard_index >= 0.68] = 2

            X_raw = np.column_stack([flood_ret, pga_seismic, asset_age, drainage_cap])
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X_raw)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=test_size, random_state=seed)

            return QNNDataset(
                name="infrastructure_risk_multiclass",
                task_type="multiclass_classification",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=4,
                num_classes=3,
                feature_names=["Flood_Return_Period_Yrs", "PGA_Seismic_g", "Structural_Age_Yrs", "Drainage_Capacity_Pct"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic infrastructure hazard vulnerability multi-class classification model.",
            )

        elif key in ("commercial_property_valuation", "property_valuation", "valuation_regression"):
            # Domain continuous regression: Price Index (k INR/sq.ft)
            fsi = rng.uniform(1.5, 4.5, size=n_samples)
            transit_km = rng.uniform(0.1, 8.0, size=n_samples)
            road_w = rng.uniform(12.0, 60.0, size=n_samples)
            footfall = rng.uniform(20.0, 100.0, size=n_samples)

            # Valuation formula (in k INR per sq.ft)
            price = (
                8.0
                + fsi * 2.2
                - transit_km * 0.8
                + (road_w / 60.0) * 3.5
                + (footfall / 100.0) * 4.0
                + rng.normal(0, noise * 2.0, size=n_samples)
            )

            X_raw = np.column_stack([fsi, transit_km, road_w, footfall])
            scaler = MinMaxScaler(feature_range=(0, np.pi))
            X_scaled = scaler.fit_transform(X_raw)
            X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, price, test_size=test_size, random_state=seed)

            return QNNDataset(
                name="commercial_property_valuation",
                task_type="regression",
                provenance="SYNTHETIC",
                num_samples=n_samples,
                num_features=4,
                num_classes=1,
                feature_names=["FSI_Utilization", "Transit_Proximity_km", "Frontage_Road_Width_m", "Footfall_Index"],
                X_train=X_tr,
                X_test=X_te,
                y_train=y_tr,
                y_test=y_te,
                description="Synthetic commercial real estate price per sq.ft valuation regression model.",
            )

        raise ValueError(
            f"Dataset '{name}' not found. Supported datasets: 'moons', 'circles', "
            f"'multiclass_blobs', 'nonlinear_sine', 'pune_land_suitability', "
            f"'infrastructure_risk_multiclass', 'commercial_property_valuation'."
        )

