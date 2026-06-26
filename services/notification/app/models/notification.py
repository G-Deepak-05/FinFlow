from sqlalchemy import Column, Integer, DateTime, String, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class Notification(Base):
    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    type = Column(String(50), nullable=False)
    payload = Column(JSON, nullable=True)
