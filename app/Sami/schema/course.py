from pydantic import BaseModel
from typing import Optional

class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    other_links: Optional[str] = None
    semester: str
    batch: int
    type: str
    image_url: Optional[str] = None
    teacher_id: int

class CourseResponse(BaseModel):
    id: int
    title: str
    code: str
    description: Optional[str]
    other_links: Optional[str]
    image_url: Optional[str]
    teacher_id: int
    running: bool

    class Config:
        orm_mode = True
