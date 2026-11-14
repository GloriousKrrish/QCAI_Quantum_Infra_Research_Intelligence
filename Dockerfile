# ==============================================================================
# QCAI — Quantum Computing & Infrastructure Intelligence Ecosystem
# Multi-Stage Production Dockerfile (Unified FastAPI + React 19 SPA)
# ==============================================================================

# ------------------------------------------------------------------------------
# Stage 1: Frontend Build (Node.js 20)
# ------------------------------------------------------------------------------
FROM node:20-slim AS frontend-builder
WORKDIR /app/frontend

# Install dependencies with caching
COPY frontend/package*.json ./
RUN npm install

# Build static assets
COPY frontend/ ./
RUN npm run build

# ------------------------------------------------------------------------------
# Stage 2: Production Runtime (Python 3.12)
# ------------------------------------------------------------------------------
FROM python:3.12-slim AS runner
WORKDIR /app

# Install system dependencies (libgomp for OpenMP / Qiskit Aer / SciPy, curl for healthchecks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python backend dependencies
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r backend/requirements.txt

# Copy backend code, data assets and configuration
COPY backend/ ./backend/
COPY docs/ ./docs/

# Copy compiled frontend assets from Stage 1 into frontend/dist for FastAPI SPA serving
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Configure runtime environment
ENV PORT=8000 \
    HOST=0.0.0.0 \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# Health probe check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Launch unified server
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
