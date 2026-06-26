from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.expense import router as expense_router
from app.core.config import settings
from app.core.minio_client import init_minio


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions: Initialize MinIO bucket
    init_minio()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set CORS origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(expense_router, prefix=f"{settings.API_V1_STR}/expenses", tags=["expenses"])


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}
