from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.session import engine
from app.db import base  # noqa: F401  # assure l'import des modèles
from app.api.v1 import router as api_router

app = FastAPI(
    title="AGRICO API",
    description="API FastAPI pour la gestion agricole AGRICO.",
    version="0.1.0",
)


@app.on_event("startup")
def on_startup() -> None:
    # Les modèles sont importés via app.db.base pour Alembic.
    _ = engine


@app.on_event("shutdown")
def on_shutdown() -> None:
    pass


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/healthz", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.ENVIRONMENT}
