from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session, joinedload
from app.core.database import SessionLocal
from typing import List
import uuid
import os




router = APIRouter(
    prefix="/utility",
    tags=["Utility"]
)



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        

RESOURCE_PATH=r"/home/faiak/Desktop/Projects/Web/CSEDU-WEBSITE/backend/RESOURCES"


@router.post("/upload")
def upload_file(file: UploadFile = File(...)):
    path = get_file_link(file)
    return path

def get_file_link(file: UploadFile) -> str:
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    if not RESOURCE_PATH:
        raise HTTPException(status_code=500, detail="RESOURCE_HUB not set in .env")

    os.makedirs(RESOURCE_PATH, exist_ok=True)  # Create dir if it doesn't exist

    # Generate a unique filename while preserving extension
    ext = os.path.splitext(file.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    full_path = os.path.join(RESOURCE_PATH, unique_name)

    # Save the file
    with open(full_path, "wb") as buffer:
        buffer.write(file.file.read())

    return full_path  