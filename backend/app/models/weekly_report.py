from sqlalchemy import Column, Integer, String, Text, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class WeeklyReport(Base):
    __tablename__ = "weekly_reports"

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    year = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)
    week_label = Column(String(20))
    status = Column(String(20), default="draft")
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    items = relationship("WeeklyReportItem", back_populates="report", cascade="all, delete-orphan",
                         order_by="WeeklyReportItem.sort_order")


class WeeklyReportItem(Base):
    __tablename__ = "weekly_report_items"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("weekly_reports.id"), nullable=False)
    item_number = Column(Integer)
    category = Column(String(20), default="this_week")
    task_name = Column(String(200), nullable=False)
    action_plan = Column(Text)
    output_doc = Column(String(200))
    time_orientation = Column(String(50))
    deadline = Column(Date, nullable=True)
    responsible_person = Column(String(50))
    weight = Column(Float, default=0)
    self_score = Column(Integer, nullable=True)
    completion_status = Column(String(20), default="pending")
    incomplete_reason = Column(Text)
    remark = Column(Text)
    sort_order = Column(Integer, default=0)

    report = relationship("WeeklyReport", back_populates="items")
