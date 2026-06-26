from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.notification import router as notification_router
from app.core.config import settings
import asyncio
from .kafka.consumer import start_consumer_loop

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # Start the background Kafka consumer after the app is up
    loop = asyncio.get_event_loop()
    start_consumer_loop(loop)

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

app.include_router(notification_router, prefix=f"{settings.API_V1_STR}/notification", tags=["notification"])

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}
