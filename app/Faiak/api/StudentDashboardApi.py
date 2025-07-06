from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import Date, func
from app.core.database import SessionLocal
import calendar
from datetime import timedelta
from datetime import datetime, date


from app.Faiak.model.student import Student
from app.Sami.model.schedule import Schedule
from app.Faiak.model.missingClassOnMonth import MissingClassOnMonth
from app.Faiak.model.notice import Notice
from app.Sami.model.course import Course
from app.Sami.model.assignment import Assignment
from app.Faiak.model.exam import Exam


from app.Faiak.schema.studentDashboardSchema import StudentInfo, StudentTodaysClass, StudentNotice, StudentMissingClass,StudentUpcomingTest
from typing import List





router = APIRouter(prefix="/v1/student", tags=["Student Dashboard"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        

@router.get("/dashboard/student_info/{student_id}", response_model=StudentInfo)
def get_student_info(student_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    

    num_theory_classes_today = db.query(Schedule).join(Course).filter(
        Schedule.students.any(id=student_id),
        Course.type == "Theory",
        Schedule.day == calendar.day_name[datetime.today().weekday()]
    ).count()
    
    num_assignments_due_today = (
        db.query(Assignment)
        .join(Assignment.students)
        .filter(
            Student.id == student_id,
            Assignment.due_date != None,
            Assignment.due_date.cast(Date) == datetime.today().date()
        )
        .count()
    )
        
    
    num_labs_today = (
        db.query(Schedule)
        .join(Course)  # join to Course explicitly
        .filter(
            Schedule.students.any(id=student_id),
            Course.type == "Lab",
            Schedule.day == calendar.day_name[datetime.today().weekday()]
        )
        .count()
    )
    
    num_quizzes_today = (
        db.query(Exam)
        .join(Exam.course)
        .join(Course.students)
        .filter(
            Student.id == student_id,
            Exam.type == "Quiz",
            func.date(Exam.date) == date.today()  # Compare only the date part
        )
        .count()
    )


    # Fetching student information
    student_info = StudentInfo(
        num_classes_today=num_theory_classes_today,
        num_assignments_remaining_today=num_assignments_due_today,
        num_labs_today=num_labs_today,
        num_quizzes_today=num_quizzes_today
    )
    
    print(f"student info : \n{student_info}")

    return student_info


@router.get("/dashboard/todays_classes/{student_id}", response_model=List[StudentTodaysClass])
def get_todays_classes(student_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get today's classes for the student
    today = calendar.day_name[calendar.datetime.today().weekday()]
    
    todays_classes = db.query(Schedule).join(Schedule.course)\
        .filter(
            Schedule.students.any(id=student_id),
            Schedule.day == today
        ).options(joinedload(Schedule.course)).all()
    
    if not todays_classes:
        return []
    
    # Convert to response model
    response = []
    for schedule in todays_classes:
        response.append(StudentTodaysClass(
            class_id=schedule.id,
            course_title=schedule.course.title,
            course_code=schedule.course.code,
            time=schedule.time,
            type=schedule.course.type
        ))
        
    return response



@router.get("/dashboard/notice/{student_id}", response_model=List[StudentNotice])
def get_notices(student_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get notices for the student's batch
    notices = db.query(Notice).filter(
        (Notice.batch == student.batch) | (Notice.batch.is_(None))
    ).all()
    
    if not notices:
        return []
    
    # Convert to response model
    response = []
    for notice in notices:
        response.append(StudentNotice(
            id=notice.id,
            title=notice.title,
            content=notice.content,
            batch=notice.batch,
            date=notice.date.isoformat()  # Convert to ISO format string
        ))
        
    return response


@router.get("/dashboard/missing_classes/{student_id}", response_model=List[StudentMissingClass])
def get_missing_classes(student_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get missing classes for the student
    missing_classes = db.query(MissingClassOnMonth).filter(MissingClassOnMonth.student_id == student_id).all()
    
    if not missing_classes:
        return []
    
    # Convert to response model
    response = []
    for missing_class in missing_classes:
        response.append(StudentMissingClass(
            month=missing_class.month,
            year=missing_class.year,
            percentage_classes=missing_class.percentage_classes
        ))
        
    return response

@router.get("/dashboard/upcoming_tests/{student_id}", response_model=List[StudentUpcomingTest])
def get_upcoming_tests(student_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get upcoming tests for the student
    today = calendar.datetime.today().date()
    thirty_days_later = today + timedelta(days=30)

    upcoming_tests = db.query(Schedule).join(Schedule.course).join(Schedule.exams)\
        .filter(
            Schedule.students.any(id=student_id),
            Schedule.exams.date >= today,
            Schedule.exams.date <= thirty_days_later
        ).options(joinedload(Schedule.course)).all()
    
    if not upcoming_tests:
        return []
    
    # Convert to response model
    response = []
    for schedule in upcoming_tests:
        for exam in schedule.exams:
            response.append(StudentUpcomingTest(
                id=exam.id,
                name=exam.name,
                date=exam.date.isoformat(),  # Convert to ISO format string
                duration=exam.duration,
                room=exam.room,
                type=exam.type,
                course_id=schedule.course.id,
                course_title=schedule.course.title,
                course_code=schedule.course.code
            ))
            
    return response



