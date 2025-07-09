from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.Sami.model.userModel import User
from app.Sami.model.meeting import Meeting
from app.Sami.model.rsvp import RSVP
from app.Sami.schema.meeting import MeetingCreate, MeetingResponse, RSVPRequest
from datetime import datetime

router = APIRouter(prefix="/v1/meetings", tags=["Meetings"])


@router.post("/", response_model=MeetingResponse)
def create_meeting(data: MeetingCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.created_by).first()
    if not user or user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create meetings")

    meeting = Meeting(**data.dict())
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


@router.get("/upcoming", response_model=list[MeetingResponse])
def upcoming_meetings(db: Session = Depends(get_db)):
    return db.query(Meeting).filter(Meeting.date_time > datetime.now()).all()


@router.post("/rsvp")
def submit_rsvp(rsvp: RSVPRequest, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == rsvp.meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    user = db.query(User).filter(User.id == rsvp.user_id).first()
    if not user or user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can RSVP")

    existing = db.query(RSVP).filter(
        RSVP.meeting_id == rsvp.meeting_id,
        RSVP.user_id == rsvp.user_id
    ).first()

    if existing:
        existing.response = rsvp.response
    else:
        db.add(RSVP(**rsvp.dict()))

    db.commit()

    if rsvp.response.lower() == "yes":
        return {
            "message": "RSVP submitted",
            "meeting_url": meeting.meeting_url
        }
    else:
        return {"message": "RSVP submitted"}
