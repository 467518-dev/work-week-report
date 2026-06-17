from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text)
    status = Column(String(20), default="active")
    progress_status = Column(String(20), default="normal")  # normal / delayed / paused
    delay_days = Column(Integer, default=0)  # 延期天数，仅 progress_status=delayed 时有效
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    status_reports = relationship("ProjectStatusReport", back_populates="project", cascade="all, delete-orphan")


class ProjectStatusReport(Base):
    __tablename__ = "project_status_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    year = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)
    completed_count = Column(Integer, default=0)
    in_progress_count = Column(Integer, default=0)
    pending_count = Column(Integer, default=0)
    status_description = Column(Text)
    screenshot_path = Column(String(300), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="status_reports")
