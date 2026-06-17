from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class ExportHistory(Base):
    __tablename__ = "export_history"

    id = Column(Integer, primary_key=True, index=True)
    export_type = Column(String(10), nullable=False)
    year = Column(Integer)
    week_number = Column(Integer)
    month = Column(Integer, nullable=True)
    file_path = Column(String(300))
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
