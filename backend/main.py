from fastapi import FastAPI

from app.api.errors import router as errors_router
from app.api.health import router as health_router

app = FastAPI(title="DebugMind API")
app.include_router(health_router)
app.include_router(errors_router)
