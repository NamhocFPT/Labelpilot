from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import annotate, batches, export, health, pipeline, review
from app.core.config import get_settings

app = FastAPI(title="M26 Labeling API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().api_cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (health, batches, pipeline, annotate, review, export):
    app.include_router(r.router)
