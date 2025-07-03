from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.core.database import Base

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    course_id = Column(Integer, ForeignKey("courses.id"))
    due_date = Column(DateTime)
