# app/schemas/click_log.py

from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ClickLogCreate(BaseModel):
    query: str
    document_id: int
    rank_position: int


class ClickLogResponse(ClickLogCreate):
    id: int
    clicked_at: datetime

    model_config = ConfigDict(from_attributes=True)
