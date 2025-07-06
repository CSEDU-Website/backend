from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.core.database import SessionLocal
from typing import List


from app.Faiak.model.student import Student
from app.Sami.model.schedule import Schedule

from app.Faiak.schema.studentsMyCourseSchema import MyCourse


router = APIRouter(prefix="/v1/student/courses", tags=["Student My Classes"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        
@router.get("/my_classes/{student_id}", response_model=List[MyCourse])
def get_student_all_my_classes(student_id: int, db: Session = Depends(get_db)):
    
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Fetch all courses the student is enrolled in
    courses = db.query(Schedule).join(Schedule.course)\
        .options(joinedload(Schedule.course))\
        .filter(Schedule.students.any(id=student_id)).all()
    
    if not courses:
        return []
    
    my_courses = []
    for schedule in courses:
        my_courses.append(MyCourse(
            id=schedule.course.id,
            title=schedule.course.title,
            code=schedule.course.code,
            description=schedule.course.description,
            type=schedule.course.type,
            image_url=schedule.course.image_url,
            semester=schedule.course.semester,
            batch=schedule.course.batch,
            running=schedule.course.running
        ))
    return my_courses


@router.get("/get_class/{student_id}/{course_id}", response_model=MyCourse)
def get_student_class(student_id: int, course_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Fetch the specific course the student is enrolled in
    schedule = db.query(Schedule).join(Schedule.course)\
        .options(joinedload(Schedule.course))\
        .filter(Schedule.students.any(id=student_id), Schedule.course.id == course_id).first()
    
    if not schedule:
        raise HTTPException(status_code=404, detail="Course not found")
    
    return MyCourse(
        id=schedule.course.id,
        title=schedule.course.title,
        code=schedule.course.code,
        description=schedule.course.description,
        type=schedule.course.type,
        image_url=schedule.course.image_url,
        semester=schedule.course.semester,
        batch=schedule.course.batch,
        running=schedule.course.running
    )


@router.get("/enroll_by_code/{student_id}/{course_code}", response_model=MyCourse)
def enroll_by_code(student_id: int, course_code : str, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Find the course by code
    schedule = db.query(Schedule).join(Schedule.course)\
        .options(joinedload(Schedule.course))\
        .filter(Schedule.course.code == course_code).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Check if student is already enrolled
    if student in schedule.students:
        raise HTTPException(status_code=400, detail="Student already enrolled in this course")

    # Enroll the student
    schedule.students.append(student)
    db.commit()
    db.refresh(schedule)

    return MyCourse(
        id=schedule.course.id,
        title=schedule.course.title,
        code=schedule.course.code,
        description=schedule.course.description,
        type=schedule.course.type,
        image_url=schedule.course.image_url,
        semester=schedule.course.semester,
        batch=schedule.course.batch,
        running=schedule.course.running
    )
    
    

@router.get("/leave_class/{student_id}/{course_id}", response_model=dict)
def leave_class(student_id: int, course_id: int, db: Session = Depends(get_db)):
    # Check if student exists
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Find the schedule/course
    schedule = db.query(Schedule).join(Schedule.course)\
        .options(joinedload(Schedule.course))\
        .filter(Schedule.course.id == course_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Check if student is enrolled
    if student not in schedule.students:
        raise HTTPException(status_code=400, detail="Student not enrolled in this course")
    
    # Remove the student from the course
    schedule.students.remove(student)
    db.commit()
    db.refresh(schedule)
    
    return {"detail": "Successfully left the course"}





