"""
Phase 06 — Infrastructure Intelligence Master Orchestrator.
Coordinates the end-to-end evaluation pipeline across transportation, logistics,
utilities, environmental overlays, network resilience, gap analysis, and suitability scoring.
Persists execution records to SQLite WAL storage for complete auditability.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import sqlite3
import time
from typing import Any, Dict, List, Optional

from backend.app.engines.data_acquisition.storage_manager import get_storage_manager
from backend.app.engines.infrastructure_intelligence.environmental_engine import (
    EnvironmentalIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_normalizer import (
    InfrastructureNormalizer,
)
from backend.app.engines.infrastructure_intelligence.infrastructure_scenarios import (
    InfrastructureScenarioEngine,
)
from backend.app.engines.infrastructure_intelligence.logistics_engine import (
    LogisticsIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.network_resilience import (
    NetworkResilienceEngine,
)
from backend.app.engines.infrastructure_intelligence.provenance import (
    InfrastructureProvenanceManager,
)
from backend.app.engines.infrastructure_intelligence.schemas import (
    DevelopmentUseCase,
    InfrastructureSiteEvaluation,
    SiteEvaluationRequest,
)
from backend.app.engines.infrastructure_intelligence.suitability_engine import (
    InfrastructureSuitabilityEngine,
)
from backend.app.engines.infrastructure_intelligence.transportation_engine import (
    TransportationIntelligenceEngine,
)
from backend.app.engines.infrastructure_intelligence.utilities_engine import (
    UtilitiesIntelligenceEngine,
)


class InfrastructureOrchestrator:
    """
    Central execution engine coordinating all specialized infrastructure intelligence modules.
    """

    def __init__(self) -> None:
        self.normalizer = InfrastructureNormalizer()
        self.transport_engine = TransportationIntelligenceEngine()
        self.logistics_engine = LogisticsIntelligenceEngine()
        self.utilities_engine = UtilitiesIntelligenceEngine()
        self.environmental_engine = EnvironmentalIntelligenceEngine()
        self.resilience_engine = NetworkResilienceEngine()
        self.suitability_engine = InfrastructureSuitabilityEngine()
        self.scenario_engine = InfrastructureScenarioEngine()
        self.storage = get_storage_manager()
        self._ensure_storage_table()

    def _ensure_storage_table(self) -> None:
        """Create infrastructure_evaluations table in SQLite if absent."""
        try:
            conn = self.storage.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS infrastructure_evaluations (
                    evaluation_id TEXT PRIMARY KEY,
                    site_id TEXT,
                    site_name TEXT,
                    lat REAL,
                    lng REAL,
                    target_use_case TEXT,
                    composite_suitability_score REAL,
                    suitability_tier TEXT,
                    evaluation_payload_json TEXT,
                    provenance_hash TEXT,
                    created_at TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_infra_eval_coords 
                ON infrastructure_evaluations(lat, lng);
            """)
            conn.commit()
        except Exception:
            pass

    def evaluate_site(self, request: SiteEvaluationRequest) -> InfrastructureSiteEvaluation:
        """
        Executes end-to-end infrastructure intelligence evaluation for a given coordinate.
        """
        start_time = time.perf_counter()

        # 1. Coordinate Validation
        is_valid, msg = self.normalizer.validate_coordinates(request.lat, request.lng)
        if not is_valid:
            raise ValueError(f"Invalid coordinate: {msg}")

        site_id = request.site_id or f"site_{int(time.time() * 1000) % 1000000}"
        eval_id = f"eval_infra_{site_id}_{int(time.time())}"

        # 2. Execute Specialized Engines
        transport = self.transport_engine.analyze_transportation(request.lat, request.lng)
        logistics = self.logistics_engine.analyze_logistics(request.lat, request.lng)
        utilities = self.utilities_engine.analyze_utilities(request.lat, request.lng)
        environmental = self.environmental_engine.analyze_environmental(request.lat, request.lng)
        resilience = self.resilience_engine.evaluate_resilience(request.lat, request.lng)

        # 3. Spatial Gap Analysis
        gaps = self.scenario_engine.analyze_infrastructure_gaps(
            transport_gaps=transport.connectivity_gaps,
            utility_gaps=utilities.identified_utility_gaps,
            restriction_flags=environmental.restriction_flags,
            road_density=transport.road_density_km_per_sqkm,
        )

        # 4. Multi-Criteria Development Suitability
        suitability = self.suitability_engine.evaluate_suitability(
            use_case=request.target_use_case,
            transport=transport,
            logistics=logistics,
            utilities=utilities,
            environmental=environmental,
            resilience=resilience,
            custom_weights=request.custom_weights,
        )

        # 5. Provenance & Cryptographic Signature
        payload_for_hash = {
            "evaluation_id": eval_id,
            "site_id": site_id,
            "lat": request.lat,
            "lng": request.lng,
            "target_use_case": request.target_use_case.value,
            "composite_score": suitability.composite_suitability_score,
            "factor_scores": suitability.factor_scores,
        }
        provenance_hash = InfrastructureProvenanceManager.compute_sha256_hash(payload_for_hash)
        now_iso = datetime.now(timezone.utc).isoformat()

        # 6. Assemble Final DTO
        result = InfrastructureSiteEvaluation(
            evaluation_id=eval_id,
            site_id=site_id,
            site_name=request.site_name,
            lat=request.lat,
            lng=request.lng,
            target_use_case=request.target_use_case,
            transportation=transport,
            logistics=logistics,
            utilities=utilities,
            environmental=environmental,
            resilience=resilience,
            gaps=gaps,
            suitability=suitability,
            provenance_hash=provenance_hash,
            evaluated_at=now_iso,
        )

        # 7. Persist to SQLite WAL Database
        try:
            conn = self.storage.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO infrastructure_evaluations (
                    evaluation_id, site_id, site_name, lat, lng,
                    target_use_case, composite_suitability_score, suitability_tier,
                    evaluation_payload_json, provenance_hash, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                eval_id,
                site_id,
                request.site_name,
                request.lat,
                request.lng,
                request.target_use_case.value,
                suitability.composite_suitability_score,
                suitability.suitability_tier.value,
                result.model_dump_json(),
                provenance_hash,
                now_iso,
            ))
            conn.commit()
        except Exception:
            pass

        return result

    def get_evaluation(self, evaluation_id: str) -> Optional[InfrastructureSiteEvaluation]:
        """Retrieve historical evaluation from SQLite storage."""
        try:
            conn = self.storage.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT evaluation_payload_json FROM infrastructure_evaluations
                WHERE evaluation_id = ?
            """, (evaluation_id,))
            row = cursor.fetchone()
            if row:
                return InfrastructureSiteEvaluation.model_validate_json(row[0])
        except Exception:
            pass
        return None


# Global Orchestrator Singleton
_ORCHESTRATOR_INSTANCE: Optional[InfrastructureOrchestrator] = None


def get_infrastructure_orchestrator() -> InfrastructureOrchestrator:
    global _ORCHESTRATOR_INSTANCE
    if _ORCHESTRATOR_INSTANCE is None:
        _ORCHESTRATOR_INSTANCE = InfrastructureOrchestrator()
    return _ORCHESTRATOR_INSTANCE
