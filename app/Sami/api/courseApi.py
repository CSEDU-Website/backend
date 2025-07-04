from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import shutil
from app.core.database import get_db
from app.Sami.model.course import Course
from app.Sami.schema.course import CourseResponse, CourseCreate

router = APIRouter(prefix="/v1/courses", tags=["Courses"])

@router.post("/create", response_model=CourseResponse)
def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    image_url = None
    if image_url:
        if image_url.content_type not in ["image/png", "image/jpeg"]:
            raise HTTPException(status_code=400, detail="Invalid image type")
        file_path = f"static/uploads/{image_url.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image_url.file, buffer)
        image_url = file_path

    course = Course(
        title=course.title,
        code=course.code,
        description=course.description,
        other_links=course.other_links,
        teacher_id=course.teacher_id,
        image_url=course.image_url
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.delete("/delete/course{course_id}")
def delete_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    db.delete(course)
    db.commit()
    return {"detail": f"Course with ID {course_id} has been deleted."}
