from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base

class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    name_en = Column(String(50), unique=True, nullable=False)
    sort_order = Column(Integer, default=0)
    leader_id = Column(Integer, ForeignKey("users.id"), nullable=True)
