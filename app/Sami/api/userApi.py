from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.Sami.schema.userSchema import UserCreate, UserLogin, UserResponse
from app.Sami.model.userModel import User
from app.Sami.model.teacher import Teacher
from app.core.database import SessionLocal
from passlib.context import CryptContext

router = APIRouter(prefix="/v1/auth", tags=["Auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = pwd_context.hash(user.password)
    new_user = User(
        email=user.email,
        hashed_password=hashed_password,
        role=user.role  # ✅ Save role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)


    if new_user.role == "teacher":
        teacher = Teacher(
            user_id=new_user.id,
          #  username=user.email.split("@")[0]  # or use a UUID, or custom logic
        )
        db.add(teacher)
        db.commit()

    return new_user


@router.post("/login", response_model=UserResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid email")

    if not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid password")

    return db_user  # ✅ this will match UserResponse fields
