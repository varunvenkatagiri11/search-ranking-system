from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.click_log import ClickLog
from app.schemas.click_log import ClickLogCreate, ClickLogResponse

router = APIRouter()


@router.post("/click", response_model=ClickLogResponse)
def log_click(click: ClickLogCreate, db: Session = Depends(get_db)):
    db_click = ClickLog(**click.model_dump())
    db.add(db_click)
    db.commit()
    db.refresh(db_click)
    return db_click
