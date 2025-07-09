from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.core.database import SessionLocal
from typing import List
from datetime import datetime

from app.Faiak.model.notice import Notice


from app.Faiak.schema.studentNoticeSchema import NoticeOut


router = APIRouter(
    prefix="/student/notice",
    tags=["Student NoticeBoard"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        



@router.get("/upcoming", response_model=List[NoticeOut])
def list_all_upcoming_notices_in_asc_order(db: Session = Depends(get_db), batch: int = None):
    query = db.query(Notice).filter(Notice.date >= datetime.now())

    if batch is not None:
        query = query.filter((Notice.batch == batch) | (Notice.batch == None))  # batch-specific or for all

    notices = query.order_by(Notice.date.asc()).all()
    return notices


@router.get("/{notice_id}", response_model=NoticeOut)
def get_specific_notice(notice_id: int, db: Session = Depends(get_db)):
    notice = db.query(Notice).filter(Notice.id == notice_id).first()

    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    return notice
