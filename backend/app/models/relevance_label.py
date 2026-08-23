# app/models/relevance_label.py

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class RelevanceLabel(Base):
    __tablename__ = "relevance_labels"

    id = Column(Integer, primary_key=True, index=True)

    # The search query this label applies to.
    query = Column(String, nullable=False, index=True)

    # Postgres id of the labeled document.
    document_id = Column(Integer, nullable=False)

    # Graded relevance: 0 = not relevant, 3 = highly relevant.
    label = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
