"""
Quantum Estate X — FastAPI Application Entry Point.

Configures CORS, registers all API routers, and exposes the health
check endpoint.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.api.routes_land import router as land_router
from backend.app.api.routes_quantum import router as quantum_router
from backend.app.api.routes_workflow import router as workflow_router
from backend.app.api.routes_geospatial import router as geospatial_router
from backend.app.api.routes_map import router as map_router
from backend.app.api.routes_optimization import router as optimization_router
from backend.app.api.routes_vqc import router as vqc_router
from backend.app.api.routes_qnn import router as qnn_router
from backend.app.api.routes_kernels import router as kernels_router
from backend.app.api.routes_hybrid_qml import router as hybrid_qml_router
from backend.app.api.routes_qml_research import router as qml_research_router
from backend.app.api.routes_optimization_research import router as optimization_research_router
from backend.app.api.routes_intelligence import router as intelligence_router
from backend.app.api.routes_data import router as data_router
from backend.app.api.routes_infrastructure_intelligence import router as infrastructure_router
from backend.app.api.routes_development_intelligence import router as development_router
from backend.app.api.routes_quantum_core import router as quantum_core_router
from backend.app.api.routes_quantum_execution import router as quantum_execution_router
from backend.app.api.routes_quantum_research import router as quantum_research_router
from backend.app.api.routes_quantum_benchmark import router as quantum_benchmark_router

# ═══════════════════════════════════════════════════════════════════════
# APPLICATION FACTORY
# ═══════════════════════════════════════════════════════════════════════

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS Middleware ───────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"^https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routers ─────────────────────────────────────────────────
app.include_router(land_router)
app.include_router(quantum_router)
app.include_router(workflow_router)
app.include_router(geospatial_router)
app.include_router(map_router)
app.include_router(optimization_router)
app.include_router(vqc_router)
app.include_router(qnn_router)
app.include_router(kernels_router)
app.include_router(hybrid_qml_router)
app.include_router(qml_research_router)
app.include_router(optimization_research_router)
app.include_router(intelligence_router)
app.include_router(data_router)
app.include_router(infrastructure_router)
app.include_router(development_router)
app.include_router(quantum_core_router)
app.include_router(quantum_execution_router)
app.include_router(quantum_research_router)
app.include_router(quantum_benchmark_router)


@app.on_event("startup")
async def startup_event() -> None:
    """Bootstrap authoritative Pune datasets and register sources on startup."""
    try:
        from backend.app.engines.data_acquisition import get_acquisition_orchestrator
        get_acquisition_orchestrator().bootstrap_canonical_datasets()
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Data bootstrap notice: {e}")


# ═══════════════════════════════════════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════════════════════════════════════


@app.get("/", tags=["Health"])
@app.get("/api/health", tags=["Health"])
async def health_check() -> dict:
    """
    Root health-check endpoint.

    Returns application metadata and operational status.
    """
    return {
        "status": "operational",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "endpoints": {
            "docs": "/docs",
            "parcels": "/api/parcels",
            "infrastructure": "/api/parcels/infrastructure",
            "optimize": "/api/quantum/optimize",
            "benchmark": "/api/quantum/benchmark/{budget_crore}",
            "workflow": "/api/workflow/pune-development",
            "intelligence": "/api/intelligence/health",
            "data": "/api/data/health",
        },
    }
