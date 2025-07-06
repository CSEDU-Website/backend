from sqlalchemy import Column, Integer, String, ForeignKey, Table
from app.core.database import Base
from sqlalchemy.orm import relationship


student_schedules = Table(
    "student_schedules",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id")),
    Column("schedule_id", Integer, ForeignKey("schedules.id"))
)


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id"))
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    day = Column(String(20))  # e.g., Monday
    time = Column(String(50))  # e.g., 10:00 AM - 12:00 PM

    course = relationship("Course", back_populates="schedules")
    teacher = relationship("Teacher", back_populates="schedules")
    students = relationship("Student", secondary=student_schedules, back_populates="schedules")

