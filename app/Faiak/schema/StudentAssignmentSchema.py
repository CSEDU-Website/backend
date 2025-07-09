from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AssignmentOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    max_marks: Optional[int] = None
    due_date: Optional[datetime] = None
    given_date: datetime
    type: str  # "Homework" or "Resource"
    file_links: Optional[dict] = None
    course_id:int
    
    
class SubmissionCreate(BaseModel):
    assignment_id: int
    student_id: int
    file_links: Optional[dict] = None
    
class SubmissionOut(BaseModel):
    id:int
    assignment_id: int
    student_id: int
    submitted_at: datetime
    checked: bool
    file_links: Optional[dict] = None
    marks: Optional[int] = None
    
class SubmissionUpdate(BaseModel):
    assignment_id: int
    student_id: int
    file_links: Optional[dict] = None
