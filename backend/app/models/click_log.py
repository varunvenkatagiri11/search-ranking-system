# app/models/click_log.py

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class ClickLog(Base):
    __tablename__ = "click_logs"

    id = Column(Integer, primary_key=True, index=True)

    # The search query that produced this click.
    query = Column(String, nullable=False, index=True)

    # Postgres id of the document that was clicked.
    document_id = Column(Integer, nullable=False)

    # Position of the clicked result in the ranked list (0-indexed).
    rank_position = Column(Integer, nullable=False)

    clicked_at = Column(DateTime(timezone=True), server_default=func.now())
