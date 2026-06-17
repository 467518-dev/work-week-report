from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from app.database import Base

class CompanyTask(Base):
    __tablename__ = "company_tasks"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    strategy_level = Column(String(100))
    strategy_map = Column(Text)
    project_owner = Column(String(50))
    assistant = Column(String(50))
    strategy_code = Column(String(50))
    company_action = Column(Text)
    dept_action = Column(Text)
    milestone_output = Column(String(200))
    deadline = Column(Date, nullable=True)
    responsible_person = Column(String(50))
    task_assistant = Column(String(50))
    status = Column(String(20), default="pending")
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    sort_order = Column(Integer, default=0)
