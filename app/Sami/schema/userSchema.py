from pydantic import BaseModel, EmailStr
from typing import Literal

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Literal["student", "teacher", "admin"]  # ✅ New required role field

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str  # ✅ Include role in response

    class Config:
        from_attributes = True  # for Pydantic v2
