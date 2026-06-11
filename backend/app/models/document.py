# app/models/document.py

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class Document(Base):
    __tablename__ = "documents"

    # Primary key — Postgres auto-increments this on every insert.
    # index=True builds a B-tree index so lookups by id are O(log n).
    id = Column(Integer, primary_key=True, index=True)

    # Title of the document — required, indexed for potential title-based filtering.
    title = Column(String, nullable=False, index=True)

    # Full body text — Text type = unbounded Postgres TEXT column.
    # This is what OpenSearch will tokenize and rank against queries.
    content = Column(Text, nullable=False)

    # Source URL of the original document — optional.
    url = Column(String, nullable=True)

    # Category label: "tutorial", "github_readme", "stackoverflow", etc.
    # Later used as a ranking feature.
    source_type = Column(String, nullable=True)

    # Comma-separated tags: "java, trees, data-structures"
    # Stored as plain text for now, parsed when needed.
    tags = Column(String, nullable=True)

    # Timestamp set automatically by Postgres at insert time.
    # server_default means the DB sets this — not Python code.
    # Later used as a recency ranking feature.
    created_at = Column(DateTime(timezone=True), server_default=func.now())