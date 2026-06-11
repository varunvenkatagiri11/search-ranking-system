# app/schemas/document.py

from pydantic import BaseModel
from pydantic import ConfigDict
from datetime import datetime
from typing import Optional


# Shared fields between create and response.
# Both inherit from here — avoids duplicating title, content, etc.
class DocumentBase(BaseModel):
    title: str
    content: str
    url: Optional[str] = None
    source_type: Optional[str] = None
    tags: Optional[str] = None


# What the client sends in POST /documents.
# Does NOT include id or created_at — the database sets those.
# Inherits all fields from DocumentBase.
class DocumentCreate(DocumentBase):
    pass


# What the API returns when reading a document.
# Adds id and created_at which the database populates.
class DocumentResponse(DocumentBase):
    id: int
    created_at: datetime

    # from_attributes=True lets Pydantic read fields off a SQLAlchemy
    # model object directly instead of requiring a plain dict.
    # Without this, serializing a Document ORM object will raise an error.
    model_config = ConfigDict(from_attributes=True)