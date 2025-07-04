from pydantic import BaseModel, HttpUrl
from typing import List, Optional

class ResearchPaperSchema(BaseModel):
    id: Optional[int]
    paper_link: HttpUrl

class TeacherProfileUpdate(BaseModel):
    first_name: str
    last_name: str
    username: str
    phone: str
    work: Optional[str]
    bio: Optional[str]
    profile_image: Optional[str]

    website: Optional[str]
    google_scholar: Optional[str]
    academia: Optional[str]
    linkedin: Optional[str]
    twitter: Optional[str]
    whatsapp: Optional[str]
    researchgate: Optional[str]

    papers: List[ResearchPaperSchema] = []

class TeacherProfileResponse(TeacherProfileUpdate):
    id: int

    class Config:
        orm_mode = True
