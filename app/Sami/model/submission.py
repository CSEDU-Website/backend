from sqlalchemy import Column, Integer, DateTime, Boolean, ForeignKey
from app.core.database import Base
from datetime import datetime

class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"))
    student_id = Column(Integer)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    checked = Column(Boolean, default=False)
