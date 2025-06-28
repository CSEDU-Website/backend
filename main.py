from fastapi import FastAPI

app = FastAPI()


from app.core.database import Base, engine
from app.models.user import User  # this is important to register the model

# Create the tables
Base.metadata.create_all(bind=engine)

@app.get('/')
def read_root():
    return {'message': 'CSEDU Backend is running'}

from app.api import auth
app.include_router(auth.router)


