from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from passlib.context import CryptContext


from app.Sami.model.userModel import User
from app.Sami.model.teacher import Teacher
from app.Faiak.model.student import Student


from app.Sami.schema.userSchema import UserCreate, UserLogin, UserResponse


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
    
    print("Registering user:", user.email, "with role:", user.role)
    
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = pwd_context.hash(user.password)
    
    user.role = user.role.lower()
    
    new_user = User(
        email=user.email,
        hashed_password=hashed_password,
        role=user.role 
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)


    if new_user.role == "teacher":
        teacher = Teacher(
            user_id=new_user.id,
        )
        db.add(teacher)
        db.commit()
    elif new_user.role == "student":
        student = Student(
            user_id=new_user.id,
            batch=user.batch  
        )
        db.add(student)
        db.commit()
    elif new_user.role == "admin":
        HTTPException(status_code=400, detail="Admin role is not allowed for registration")

    return UserResponse(
        id=new_user.id,
        email=new_user.email,
        role=new_user.role 
    )


@router.post("/login", response_model=UserResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    
    print("Logging in user:", user.email)
    
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid email")

    if not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid password")

    return UserResponse(
        id=db_user.id,
        email=db_user.email,
        role=db_user.role  
    )
