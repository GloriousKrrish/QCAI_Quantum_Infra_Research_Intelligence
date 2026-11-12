"""
orchestration.py - Master Intelligence Workflow Orchestration Engine.

Phase 05.8 Intelligence Integration Layer:
Coordinates data normalization, feature engineering, suitability, risk,
financial feasibility, QML predictions, and decision synthesis with audit ledgers.
"""

from __future__ import annotations
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Union

from .data_normalizer import IntelligenceDataNormalizer
from .feature_builder import IntelligenceFeatureBuilder
from .suitability_pipeline import SuitabilityIntelligencePipeline
from .risk_pipeline import RiskIntelligencePipeline
from .financial_pipeline import FinancialIntelligencePipeline
from .qml_integration import QMLIntelligenceAdapter
from .decision_engine import DecisionIntelligenceEngine
from .provenance_validator import IntelligenceProvenanceValidator
from .schemas import (
    NormalizedParcelData,
    ParcelEvaluationRequest,
    BatchParcelEvaluationRequest,
    DecisionReportResponse,
    ExecutionTraceRecord,
)
from backend.app.engines.data_acquisition.storage_manager import get_storage_manager


class IntelligenceOrchestrator:
    """
    Central coordinator orchestrating the full quantum-classical real estate intelligence lifecycle.
    """

    # In-memory ledger for execution traces and generated reports
    _execution_ledger: Dict[str, ExecutionTraceRecord] = {}
    _reports_ledger: Dict[str, DecisionReportResponse] = {}

    @classmethod
    def evaluate_parcel(
        cls,
        request: ParcelEvaluationRequest,
    ) -> DecisionReportResponse:
        """
        Executes end-to-end evaluation pipeline for a single parcel.
        """
        t0 = time.perf_counter()
        exec_id = f"exec_intel_{uuid.uuid4().hex[:8]}"
        target_id = request.parcel_id or "UNKNOWN"
        errors: List[str] = []

        try:
            # 1. Resolve raw parcel data
            if request.custom_parcel:
                raw_parcel = request.custom_parcel
            elif request.parcel_id:
                # First check database for registered parcel
                from backend.app.engines.real_estate.land_intelligence import get_parcel_by_id
                db_p = get_parcel_by_id(request.parcel_id)
                if db_p:
                    raw_parcel = db_p
                else:
                    # Lookup in default candidates map or fallback
                    from .optimization_integration import DEFAULT_CANDIDATE_PARCELS
                    parcels_map = {p["id"]: p for p in DEFAULT_CANDIDATE_PARCELS}
                    raw_parcel = parcels_map.get(request.parcel_id, {
                        "id": request.parcel_id,
                        "name": f"Parcel {request.parcel_id}",
                        "latitude": 18.55,
                        "longitude": 73.80,
                        "area_acres": 5.0,
                        "price_crore": request.budget_cr * 0.5,
                        "road_score": 75.0,
                        "transit_score": 70.0,
                        "environmental_hazard_penalty": 10.0,
                        "electricity_score": 80.0,
                        "zone_type": "residential",
                    })
            else:
                raise ValueError("Must provide either 'parcel_id' or 'custom_parcel'.")

            # 2. Normalize parcel data
            norm_parcel = IntelligenceDataNormalizer.normalize_parcel(raw_parcel)
            target_id = norm_parcel.parcel_id

            # 3. Build features & suitability
            suitability_res = SuitabilityIntelligencePipeline.evaluate(norm_parcel)

            # 4. Evaluate risk dimensions
            risk_res = RiskIntelligencePipeline.evaluate(norm_parcel)

            # 5. Evaluate financial feasibility
            financial_res = FinancialIntelligencePipeline.evaluate(norm_parcel, budget_cr=request.budget_cr)

            # 6. Quantum ML Inference (if requested)
            qml_res = None
            if request.run_qml:
                qml_res = QMLIntelligenceAdapter.predict(
                    parcel=norm_parcel,
                    model_type=request.qml_model,
                    task="suitability",
                )

            # 7. Synthesize Decision Report
            report = DecisionIntelligenceEngine.synthesize_decision(
                parcel=norm_parcel,
                suitability=suitability_res,
                risk=risk_res,
                financial=financial_res,
                qml_assessment=qml_res,
                execution_id=exec_id,
            )

            # 8. Record audit trace
            duration_ms = (time.perf_counter() - t0) * 1000.0
            trace = ExecutionTraceRecord(
                execution_id=exec_id,
                timestamp=time.time(),
                created_at_iso=datetime.now(timezone.utc).isoformat(),
                task_type="parcel_evaluation",
                target_ids=[target_id],
                status="SUCCESS",
                duration_ms=round(duration_ms, 2),
                summary=f"Evaluated {target_id}: Rec {report.recommendation}, Score {suitability_res.composite_suitability_score:.1f}, ROI {financial_res.baseline_roi_pct:.1f}%.",
                errors=[],
                reproducibility_hash=report.reproducibility_hash,
            )
            cls._execution_ledger[exec_id] = trace
            cls._reports_ledger[report.report_id] = report

            # Phase 05.9 Persistent SQLite Storage Bridge (Survives Server Restart)
            try:
                sm = get_storage_manager()
                sm.save_intelligence_execution(exec_id, target_id, trace.model_dump())
                from .report_generator import DecisionReportGenerator
                md = DecisionReportGenerator.to_markdown(report)
                sm.save_intelligence_report(report.report_id, exec_id, md, "SUCCESS")
                sm.save_intelligence_execution(f"report_{report.report_id}", target_id, report.model_dump())
            except Exception:
                pass

            return report

        except Exception as e:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            trace = ExecutionTraceRecord(
                execution_id=exec_id,
                timestamp=time.time(),
                created_at_iso=datetime.now(timezone.utc).isoformat(),
                task_type="parcel_evaluation",
                target_ids=[target_id],
                status="FAILED",
                duration_ms=round(duration_ms, 2),
                summary=f"Evaluation failed for {target_id}: {str(e)}",
                errors=[str(e)],
                reproducibility_hash="ERROR_NO_HASH",
            )
            cls._execution_ledger[exec_id] = trace
            try:
                sm = get_storage_manager()
                sm.save_intelligence_execution(exec_id, target_id, trace.model_dump())
            except Exception:
                pass
            raise e

    @classmethod
    def evaluate_batch(
        cls,
        request: BatchParcelEvaluationRequest,
    ) -> List[DecisionReportResponse]:
        """
        Executes pipeline sequentially for each parcel in the batch.
        """
        results: List[DecisionReportResponse] = []
        for pid in request.parcel_ids:
            single_req = ParcelEvaluationRequest(
                parcel_id=pid,
                budget_cr=request.budget_cr,
                run_qml=request.run_qml,
            )
            report = cls.evaluate_parcel(single_req)
            results.append(report)
        return results

    @classmethod
    def get_execution_trace(cls, execution_id: str) -> Optional[ExecutionTraceRecord]:
        trace = cls._execution_ledger.get(execution_id)
        if trace:
            return trace
        # Restore from durable SQLite persistence across restarts
        try:
            sm = get_storage_manager()
            saved = sm.get_intelligence_execution(execution_id)
            if saved:
                trace = ExecutionTraceRecord(**saved)
                cls._execution_ledger[execution_id] = trace
                return trace
        except Exception:
            pass
        return None

    @classmethod
    def get_report(cls, report_id: str) -> Optional[DecisionReportResponse]:
        report = cls._reports_ledger.get(report_id)
        if report:
            return report
        # Restore from durable SQLite persistence across restarts
        try:
            sm = get_storage_manager()
            saved = sm.get_intelligence_execution(f"report_{report_id}")
            if saved:
                report = DecisionReportResponse(**saved)
                cls._reports_ledger[report_id] = report
                return report
        except Exception:
            pass
        return None

