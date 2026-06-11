# app/db/database.py

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Read the database URL from environment variable.
# Locally (without Docker): set this env var or hardcode for dev.
# Inside Docker: set by docker-compose.yml as DATABASE_URL.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://searchuser:searchpass@localhost:5432/searchdb"
)

# The engine is the core interface to the database.
# pool_pre_ping=True means SQLAlchemy will test the connection
# before using it — important so stale connections don't cause errors.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal is a factory for database sessions.
# autocommit=False  → you must call db.commit() to save changes
# autoflush=False   → SQLAlchemy won't auto-sync state to DB mid-session
# bind=engine       → sessions created here talk to your Postgres engine
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class for all SQLAlchemy models.
# Any class that inherits from Base gets tracked as a table.
Base = declarative_base()


# get_db is a FastAPI dependency used in route functions.
# It creates one session per request and closes it when done.
# Usage in a route:  db: Session = Depends(get_db)
def get_db():
    db = SessionLocal()
    try:
        yield db        # route handler gets the session here
    finally:
        db.close()      # always closes, even if the route threw an exception