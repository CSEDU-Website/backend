from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime




class Notice(Base):
    
    __tablename__ = "notices"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    batch = Column(Integer, nullable=True)  # e.g., "27" -- batch specific notices -- null for all batches
    date = Column(DateTime, default=datetime.now)
    
    