from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.core.database import SessionLocal
from typing import List




router = APIRouter(
    prefix="/admin/exams",
    tags=["Admin Exams"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        
def create_exam_by_admin():
    pass

def delete_exam_by_admin():
    pass

#can be searched using batch, type , course and/or room
def list_all_upcoming_exams():
    pass