from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import Base, engine
from app.routes import documents

app = FastAPI(
    title="Search Ranking System API",
    description="Backend API for storing and ranking search documents",
)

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


@app.get("/")
def health_check():
    return {"status": "ok"}