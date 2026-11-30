from __future__ import annotations

from fastapi import FastAPI

from fastapi_service.api.logging_config import setup_logging
from fastapi_service.api.routes import router

setup_logging()

app = FastAPI(title="DGA Detector ML API", version="1.0.0")
app.include_router(router)
