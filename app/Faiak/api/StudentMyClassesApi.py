from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.core.database import SessionLocal
from typing import List
from datetime import datetime


from app.Faiak.model.student import Student
from app.Sami.model.schedule import Schedule
from app.Sami.model.course import Course
from app.Sami.model.assignment import Assignment
from app.Sami.model.submission import Submission

from app.Faiak.schema.studentsMyCourseSchema import MyCourse
from app.Faiak.schema.studentAssignmentSchema import AssignmentOut, SubmissionCreate, SubmissionOut, SubmissionUpdate, AssignmentSchema, SubmissionSchema


router = APIRouter(prefix="/v1/student/courses", tags=["Student My Classes"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        


@router.post("/update/submission", response_model=SubmissionOut)
def update_submission(sub: SubmissionUpdate,db: Session = Depends(get_db ) ):
    submission = db.query(Submission).filter(Submission.assignment_id == sub.assignment_id, Submission.student_id == sub.student_id).first()
    
    if not submission:
        raise HTTPException(status_code=404, detail="submission not found")
    
    submission.file_links = sub.file_links
    submission.submitted_at = datetime.now()
    
    db.commit()
    db.refresh(submission)
    
    return SubmissionOut(
        id=submission.id,
        assignment_id=submission.assignment_id,
        student_id=submission.student_id,
        submitted_at=submission.submitted_at,
        file_links=submission.file_links,
        marks=submission.marks,
        checked=submission.checked
    )
    


@router.post("/create/submission", response_model=SubmissionOut)
def add_submission(submissionCreate : SubmissionCreate,  db: Session = Depends(get_db )):
    
    existing = db.query(Submission).filter(Submission.assignment_id == submissionCreate.assignment_id, Submission.student_id == submissionCreate.student_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Submission already exists")
    
    submission = Submission(
        assignment_id = submissionCreate.assignment_id,
        student_id = submissionCreate.student_id,
        submitted_at = datetime.now(),
        file_links = submissionCreate.file_links
    )
    
    db.add(submission)
    db.commit()
    db.refresh(submission)
    
    if not submission:
        raise HTTPException(status_code=404, detail="submission not created")
    
    return SubmissionOut(
        id=submission.id,
        assignment_id=submission.assignment_id,
        student_id=submission.student_id,
        submitted_at=submission.submitted_at,
        file_links=submission.file_links,
        marks=submission.marks,
        checked=submission.checked
    )

@router.get("/get/submission", response_model=SubmissionOut)
def get_my_submission(assignment_id:int, student_id:int, db: Session = Depends(get_db)):
    
    submission = db.query(Submission).filter(Submission.assignment_id == assignment_id, Submission.student_id == student_id).first()
    
    if not submission:
        raise HTTPException(status_code=404, detail="submission not found")
    
    
    return SubmissionOut(
        id=submission.id,
        assignment_id=submission.assignment_id,
        student_id=submission.student_id,
        submitted_at=submission.submitted_at,
        file_links=submission.file_links,
        marks=submission.marks,
        checked=submission.checked
    )
    


@router.get("/assignments/get/all", response_model=List[AssignmentOut])
def list_assignments_in_desc(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found or unauthorized")

    assignments = db.query(Assignment).filter(Assignment.course_id == course_id).order_by(Assignment.given_date.desc()).all()
    
    if not assignments:
        return []
    
    my_assignments = []
    
    for assignment in assignments:
        my_assignments.append(
            AssignmentOut(
                id=assignment.id,
                title = assignment.title,
                description = assignment.description,
                max_marks = assignment.max_marks,
                course_id = assignment.course_id,
                given_date = assignment.given_date,
                due_date = assignment.due_date,
                type = assignment.type,
                file_links = assignment.file_links
            )
        )
    
    return my_assignments

@router.get("/assignments/get/{assignment_id}", response_model=AssignmentOut)
def get_assignment_by_id(assignment_id: int, db: Session = Depends(get_db)):

    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found or unauthorized")

    return AssignmentOut(
            id=assignment.id,
            title = assignment.title,
            description = assignment.description,
            max_marks = assignment.max_marks,
            course_id = assignment.course_id,
            given_date = assignment.given_date,
            due_date = assignment.due_date,
            type = assignment.type,
            file_links = assignment.file_links
        )
    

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





