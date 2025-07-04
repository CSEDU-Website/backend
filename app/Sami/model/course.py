from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    code = Column(Text, nullable=False)  # Code = passcode
    description = Column(Text)
    other_links = Column(Text)
    image_url = Column(String(255))  # Optional image
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    running = Column(Boolean, default=True)

    teacher = relationship("Teacher", back_populates="courses")
    schedules = relationship("Schedule", back_populates="course")
