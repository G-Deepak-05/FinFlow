#!/usr/bin/env bash
set -euo pipefail
services=(user profile organization workspace rbac notification email sms ai search recommendation billing audit analytics filestorage)
BASE_DIR=$(pwd)
TEMPLATE_DIR="$BASE_DIR/services/auth"
for svc in "${services[@]}"; do
  SVC_DIR="$BASE_DIR/services/$svc"
  if [ -d "$SVC_DIR" ]; then
    echo "Service $svc already exists – skipping."
    continue
  fi
  echo "Scaffolding service: $svc"
  mkdir -p "$SVC_DIR"
  cp "$TEMPLATE_DIR/Dockerfile" "$SVC_DIR/Dockerfile"
  cp "$TEMPLATE_DIR/entrypoint.sh" "$SVC_DIR/entrypoint.sh"
  chmod +x "$SVC_DIR/entrypoint.sh"
  cp "$TEMPLATE_DIR/requirements.txt" "$SVC_DIR/requirements.txt"

  # Create minimal FastAPI app
  mkdir -p "$SVC_DIR/app/api/v1"
  cat > "$SVC_DIR/app/main.py" <<'EOF'
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.${svc} import router as svc_router
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(svc_router, prefix=f"{settings.API_V1_STR}/${svc}", tags=["${svc}"])

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}
EOF

  cat > "$SVC_DIR/app/api/v1/${svc}.py" <<'EOF'
from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["${svc}"])
def list_items():
    return []

@router.post("/", tags=["${svc}"])
def create_item(payload: dict):
    return {"id": 1, **payload}
EOF

  # Minimal config copy
  cp -r "$TEMPLATE_DIR/app/core" "$SVC_DIR/app/core"

  # Tests
  mkdir -p "$SVC_DIR/app/tests"
  cat > "$SVC_DIR/app/tests/conftest.py" <<'EOF'
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)
EOF

  cat > "$SVC_DIR/app/tests/test_${svc}.py" <<'EOF'
def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
EOF
done
