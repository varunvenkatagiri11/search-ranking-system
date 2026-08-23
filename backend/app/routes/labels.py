from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.relevance_label import RelevanceLabel
from app.schemas.relevance_label import RelevanceLabelCreate, RelevanceLabelResponse

router = APIRouter()


@router.post("/labels", response_model=RelevanceLabelResponse)
def create_label(label: RelevanceLabelCreate, db: Session = Depends(get_db)):
    db_label = RelevanceLabel(**label.model_dump())
    db.add(db_label)
    db.commit()
    db.refresh(db_label)
    return db_label


@router.get("/labels", response_model=list[RelevanceLabelResponse])
def list_labels(db: Session = Depends(get_db)):
    return db.query(RelevanceLabel).all()
