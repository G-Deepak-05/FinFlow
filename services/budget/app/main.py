from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.budget import router as budget_router
from app.core.config import settings
from app.kafka_consumer import budget_event_consumer


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions: Launch the Kafka consumer thread
    budget_event_consumer.start()
    yield
    # Shutdown actions: Clean stop of the consumer thread
    budget_event_consumer.stop()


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
app.include_router(budget_router, prefix=f"{settings.API_V1_STR}/budgets", tags=["budgets"])


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}
