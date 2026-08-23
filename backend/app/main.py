import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.models import click_log, document, relevance_label  # noqa: F401 — imported so create_all picks up their tables
from app.routes import clicks, documents, labels
from app.services import search_service

app = FastAPI(title="Search Ranking System")

# Allow the frontend (localhost:3000) to call this API during local dev.
# Locked down to actual origins in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Creates tables for any model that inherits from Base, if they
# don't already exist. Safe to run on every startup.
Base.metadata.create_all(bind=engine)

app.include_router(documents.router)
app.include_router(clicks.router)
app.include_router(labels.router)


@app.on_event("startup")
def on_startup():
    # OpenSearch may still be booting when the backend container starts,
    # so retry for up to 30s instead of failing the whole app on a race.
    deadline = time.monotonic() + 30
    while True:
        try:
            search_service.create_index_if_not_exists()
            break
        except Exception as exc:
            if time.monotonic() >= deadline:
                print(f"OpenSearch not available after 30s, skipping index setup: {exc}")
                break
            time.sleep(1)


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Search Ranking System is running"}