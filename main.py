from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust as needed
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.core.database import Base, engine
from app.Sami.model.userModel import User  # this is important to register the model
from app.Sami.model.teacher import Teacher
from app.Sami.model.course import Course
from app.Sami.model.assignment import Assignment
from app.Sami.model.submission import Submission
from app.Sami.model.activity_log import ActivityLog
from app.Sami.model.schedule import Schedule
from app.Sami.model.research_paper import ResearchPaper
from app.Sami.model.meeting import Meeting
from app.Sami.model.rsvp import RSVP
from app.Sami.model.finance_event import FinanceEvent
from app.Sami.model.student_payment import StudentPayment



# Create the tables
Base.metadata.create_all(bind=engine)

@app.get('/')
def read_root():
    return {'message': 'CSEDU Backend is running'}

from app.Sami.api import userApi
from app.Sami.api import teacherDashboardApi
from app.Sami.api import teacherProfileApi
from app.Sami.api import courseApi
from app.Sami.api import meetingApi
from app.Sami.api import financeApi
app.include_router(userApi.router)
app.include_router(teacherDashboardApi.router)
app.include_router(teacherProfileApi.router)
app.include_router(courseApi.router)
app.include_router(meetingApi.router)
app.include_router(financeApi.router)

