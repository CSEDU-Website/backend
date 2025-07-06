from pydantic import BaseModel


class SubmissionCreateSchema(BaseModel):
    assignment_id: int
    student_id: int
    submitted_at: str  # ISO format date string
    file_links: list[str] = []  # list of file links for the submission

class SubmissionSchema(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    submitted_at: str  # ISO format date string
    checked: bool = False  # default to False
    file_links: list[str] = []  # list of file links for the submission
    marks: int | None = None  # marks for the submission - null if not graded
    

class AssignmentSchema(BaseModel):
    id : int
    title: str
    description: str
    given_date: str
    max_marks: int | None = None  # maximum marks for the assignment - null if not graded
    type: str  # Enum-like behavior for assignment type, e.g., "Homework" or "Resource"
    due_date: str
    course_id: int
    file_links: list[str] = []
    my_submission : SubmissionSchema | None = None  # Optional submission details for the student
    
    





