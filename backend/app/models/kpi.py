from sqlalchemy import Column, Integer, String, Float, Text, JSON
from app.database import Base

class KpiDefinition(Base):
    __tablename__ = "kpi_definitions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    formula = Column(String(500))
    scoring_standard = Column(String(500))
    annual_weight = Column(Float, default=0)
    quarterly_weight = Column(Float, default=0)
    monthly_weight = Column(Float, default=0)
    data_source_group_id = Column(Integer, nullable=True)
    target_value = Column(Float)
    baseline_value = Column(Float)
    unit = Column(String(20))
    frequency = Column(String(20), default="monthly")
    sort_order = Column(Integer, default=0)


class KpiMonthlyScore(Base):
    __tablename__ = "kpi_monthly_scores"

    id = Column(Integer, primary_key=True, index=True)
    kpi_id = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    actual_result = Column(Float)
    score = Column(Float)
    weight_score = Column(Float)
    data_detail = Column(JSON)
    updated_at = Column(String(20))
