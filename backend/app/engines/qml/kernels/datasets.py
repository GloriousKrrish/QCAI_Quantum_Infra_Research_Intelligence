"""
datasets.py - Dataset Library & Provenance Engine for Quantum Kernel Learning.

Strict Provenance Disclosure:
  - SYNTHETIC: Mathematically generated datasets for algorithmic evaluation.
  - USER_PROVIDED: Dynamically uploaded user data.
  - VERIFIED_OPEN_DATA: Rigorously sourced from standardized public scientific repositories (e.g. UCI ML Iris).
  - VERIFIED_OFFICIAL: Legally authenticated municipal / government records.
  - UNVERIFIED: Unauthenticated experimental records.

Supported Datasets:
  1. Moons (Binary Classification, SYNTHETIC)
  2. Circles (Binary Classification, SYNTHETIC)
  3. Linearly Separable (Binary Classification, SYNTHETIC)
  4. Iris Binary (Setosa vs Versicolor, VERIFIED_OPEN_DATA)
  5. Iris Multiclass (3 Classes, VERIFIED_OPEN_DATA)
  6. Pune Land Suitability (Binary Classification, SYNTHETIC)
  7. Infrastructure Risk (3-Class Multi-Hazard, SYNTHETIC)
  8. Property Investment (Binary ROI Opportunity, SYNTHETIC)
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple, Optional, Any, List
import numpy as np
from sklearn.datasets import make_moons, make_circles, make_blobs, load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.decomposition import PCA


@dataclass
class QuantumKernelDataset:
    """Dataset container with audited provenance metadata."""
    name: str
    task_type: str  # 'binary_classification' or 'multiclass_classification'
    provenance: str  # 'SYNTHETIC', 'VERIFIED_OPEN_DATA', 'USER_PROVIDED'
    num_samples: int
    num_features: int
    num_classes: int
    feature_names: List[str]
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    description: str

    @property
    def X(self) -> np.ndarray:
        return np.vstack([self.X_train, self.X_test])

    @property
    def y(self) -> np.ndarray:
        return np.concatenate([self.y_train, self.y_test])


class QuantumKernelDatasetLibrary:
    """
    Standardized, leakage-free dataset factory for Quantum Kernel Learning.
    """

    @classmethod
    def load(
        cls,
        name: str,
        n_samples: int = 60,
        noise: float = 0.1,
        test_size: float = 0.25,
        target_qubits: Optional[int] = None,
        random_state: int = 42,
        seed: Optional[int] = None,
    ) -> QuantumKernelDataset:
        """Convenience loader supporting target_qubits PCA alignment."""
        active_seed = seed if seed is not None else random_state
        use_pca = False
        pca_comp = None
        if target_qubits is not None and target_qubits >= 2:
            use_pca = True
            pca_comp = target_qubits
        return cls.load_dataset(
            name=name,
            n_samples=n_samples,
            noise=noise,
            test_size=test_size,
            seed=active_seed,
            use_pca=use_pca,
            pca_components=pca_comp,
        )

    @classmethod
    def load_dataset(
        cls,
        name: str,
        n_samples: int = 60,
        noise: float = 0.1,
        test_size: float = 0.25,
        seed: int = 42,
        use_pca: bool = False,
        pca_components: Optional[int] = None,
    ) -> QuantumKernelDataset:
        key = name.lower().strip()
        rng = np.random.RandomState(seed)

        # ── 1. Synthetic Non-Linear Baselines ──────────────────────────
        if key in ("moons", "two_moons"):
            X_raw, y_raw = make_moons(n_samples=n_samples, noise=noise, random_state=seed)
            feat_names = ["Moons_X1", "Moons_X2"]
            provenance = "SYNTHETIC"
            desc = "Two interleaved non-linear crescent moons binary classification benchmark."
            task_type = "binary_classification"
            num_classes = 2

        elif key in ("circles", "concentric_circles"):
            X_raw, y_raw = make_circles(n_samples=n_samples, noise=noise, factor=0.5, random_state=seed)
            feat_names = ["Radial_X1", "Radial_X2"]
            provenance = "SYNTHETIC"
            desc = "Concentric circles requiring non-linear radial feature mapping."
            task_type = "binary_classification"
            num_classes = 2

        elif key in ("linearly_separable", "linear"):
            X_raw, y_raw = make_blobs(n_samples=n_samples, centers=2, n_features=2, cluster_std=1.0, random_state=seed)
            feat_names = ["Cluster_X1", "Cluster_X2"]
            provenance = "SYNTHETIC"
            desc = "Linearly separable Gaussian clusters establishing baseline SVM linearity."
            task_type = "binary_classification"
            num_classes = 2

        # ── 2. Verified Open Scientific Datasets ──────────────────────
        elif key in ("iris_binary", "binary_iris"):
            iris = load_iris()
            # Select first 100 samples (Setosa=0 and Versicolor=1)
            mask = iris.target < 2
            X_full, y_full = iris.data[mask], iris.target[mask]
            # Subsample if n_samples < 100
            if n_samples < 100:
                indices = rng.choice(100, size=min(n_samples, 100), replace=False)
                X_raw, y_raw = X_full[indices], y_full[indices]
            else:
                X_raw, y_raw = X_full, y_full
            feat_names = [f.replace(" (cm)", "") for f in iris.feature_names]
            provenance = "VERIFIED_OPEN_DATA"
            desc = "Authentic Fisher's Iris dataset: Setosa vs Versicolor binary classification."
            task_type = "binary_classification"
            num_classes = 2

        elif key in ("iris_multiclass", "iris"):
            iris = load_iris()
            X_full, y_full = iris.data, iris.target
            if n_samples < 150:
                indices = rng.choice(150, size=min(n_samples, 150), replace=False)
                X_raw, y_raw = X_full[indices], y_full[indices]
            else:
                X_raw, y_raw = X_full, y_full
            feat_names = [f.replace(" (cm)", "") for f in iris.feature_names]
            provenance = "VERIFIED_OPEN_DATA"
            desc = "Fisher's Iris 3-class botanical classification (Setosa, Versicolor, Virginica)."
            task_type = "multiclass_classification"
            num_classes = 3

        # ── 3. Real Estate Domain Datasets (Strictly Synthetic Provenance) ─
        elif key in ("pune_land_suitability", "land_suitability"):
            slope = rng.uniform(0.0, 25.0, size=n_samples)
            metro_dist = rng.uniform(0.2, 15.0, size=n_samples)
            flood_risk = rng.uniform(0.0, 1.0, size=n_samples)
            road_width = rng.uniform(6.0, 45.0, size=n_samples)

            suit_score = (
                (25.0 - slope) / 25.0 * 0.30
                + (15.0 - metro_dist) / 15.0 * 0.30
                + (1.0 - flood_risk) * 0.25
                + (road_width / 45.0) * 0.15
                + rng.normal(0, noise, size=n_samples)
            )
            y_raw = (suit_score >= 0.55).astype(int)
            X_raw = np.column_stack([slope, metro_dist, flood_risk, road_width])
            feat_names = ["Slope_Deg", "Metro_Distance_km", "Flood_Hazard_Index", "Road_Width_m"]
            provenance = "SYNTHETIC"
            desc = "Synthetic Pune parcel suitability model inspired by municipal GIS parameters."
            task_type = "binary_classification"
            num_classes = 2

        elif key in ("infrastructure_risk", "infrastructure_risk_multiclass"):
            flood_ret = rng.uniform(5.0, 100.0, size=n_samples)
            pga_seismic = rng.uniform(0.05, 0.40, size=n_samples)
            asset_age = rng.uniform(1.0, 60.0, size=n_samples)
            drainage_cap = rng.uniform(10.0, 100.0, size=n_samples)

            hazard = (
                (100.0 - flood_ret) / 100.0 * 0.35
                + (pga_seismic / 0.40) * 0.30
                + (asset_age / 60.0) * 0.20
                + (100.0 - drainage_cap) / 100.0 * 0.15
                + rng.normal(0, noise, size=n_samples)
            )
            y_raw = np.zeros(n_samples, dtype=int)
            y_raw[hazard >= 0.45] = 1
            y_raw[hazard >= 0.68] = 2

            X_raw = np.column_stack([flood_ret, pga_seismic, asset_age, drainage_cap])
            feat_names = ["Flood_Return_Period_Yrs", "PGA_Seismic_g", "Structural_Age_Yrs", "Drainage_Capacity_Pct"]
            provenance = "SYNTHETIC"
            desc = "Synthetic infrastructure hazard vulnerability multi-class classification model."
            task_type = "multiclass_classification"
            num_classes = 3

        elif key in ("property_investment", "investment_opportunity"):
            # Real Estate Investment Opportunity (1 = High Potential, 0 = Low Potential)
            rental_yield = rng.uniform(2.5, 9.0, size=n_samples)
            cap_growth = rng.uniform(3.0, 15.0, size=n_samples)
            transit_idx = rng.uniform(1.0, 10.0, size=n_samples)
            occupancy = rng.uniform(60.0, 98.0, size=n_samples)

            inv_score = (
                (rental_yield / 9.0) * 0.35
                + (cap_growth / 15.0) * 0.30
                + (transit_idx / 10.0) * 0.20
                + (occupancy / 100.0) * 0.15
                + rng.normal(0, noise, size=n_samples)
            )
            y_raw = (inv_score >= 0.58).astype(int)
            X_raw = np.column_stack([rental_yield, cap_growth, transit_idx, occupancy])
            feat_names = ["Rental_Yield_Pct", "Historical_Growth_Pct", "Transit_Access_Index", "Occupancy_Rate_Pct"]
            provenance = "SYNTHETIC"
            desc = "Synthetic commercial real estate investment opportunity classification model."
            task_type = "binary_classification"
            num_classes = 2

        else:
            raise ValueError(
                f"Unknown dataset '{name}'. Supported datasets: 'moons', 'circles', "
                f"'linearly_separable', 'iris_binary', 'iris_multiclass', "
                f"'pune_land_suitability', 'infrastructure_risk', 'property_investment'."
            )

        # ── 4. Leakage-Free Preprocessing (Fit on Train, Transform on Test) ─
        X_tr_raw, X_te_raw, y_tr, y_te = train_test_split(
            X_raw, y_raw, test_size=test_size, random_state=seed, stratify=y_raw
        )

        # Optional PCA dimensionality reduction (fitted on train only!)
        if use_pca and pca_components and pca_components < X_tr_raw.shape[1]:
            pca = PCA(n_components=pca_components, random_state=seed)
            X_tr_proc = pca.fit_transform(X_tr_raw)
            X_te_proc = pca.transform(X_te_raw)
            feat_names = [f"PCA_Comp_{i+1}" for i in range(pca_components)]
        else:
            X_tr_proc = X_tr_raw
            X_te_proc = X_te_raw

        # Angle range scaling to [0, pi] (fitted strictly on train split)
        scaler = MinMaxScaler(feature_range=(0.0, np.pi))
        X_tr = scaler.fit_transform(X_tr_proc)
        X_te = scaler.transform(X_te_proc)

        return QuantumKernelDataset(
            name=key,
            task_type=task_type,
            provenance=provenance,
            num_samples=len(X_raw),
            num_features=X_tr.shape[1],
            num_classes=num_classes,
            feature_names=feat_names,
            X_train=X_tr,
            X_test=X_te,
            y_train=y_tr,
            y_test=y_te,
            description=desc,
        )
