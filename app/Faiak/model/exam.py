from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy import Enum



class Exam(Base):
    
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    date = Column(DateTime, nullable=False)
    duration = Column(Integer, nullable=False)  # in minutes
    room = Column(String(50), nullable=True)    # room number or name
    type = Column(Enum("Midterm", "Final", "Quiz", name="exam_type"), nullable=False)  # Enum-like behavior for exam type
    course_id = Column(Integer, ForeignKey('courses.id'), nullable=False)

    course = relationship("Course", back_populates="exams") # PROBLEM HERE