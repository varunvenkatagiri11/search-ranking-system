# app/schemas/relevance_label.py

from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class RelevanceLabelCreate(BaseModel):
    query: str
    document_id: int
    label: int = Field(ge=0, le=3)


class RelevanceLabelResponse(RelevanceLabelCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
