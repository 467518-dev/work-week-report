from pydantic import BaseModel
from typing import Optional, Any

class KpiDefinitionResponse(BaseModel):
    id: int
    name: str
    formula: Optional[str] = None
    scoring_standard: Optional[str] = None
    annual_weight: Optional[float] = None
    quarterly_weight: Optional[float] = None
    monthly_weight: Optional[float] = None
    target_value: Optional[float] = None
    baseline_value: Optional[float] = None
    unit: Optional[str] = None
    frequency: Optional[str] = None

    class Config:
        from_attributes = True

class KpiScoreResponse(BaseModel):
    id: int
    kpi_id: int
    kpi_name: Optional[str] = None
    year: int
    month: int
    actual_result: Optional[float] = None
    score: Optional[float] = None
    weight_score: Optional[float] = None
    data_detail: Optional[Any] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True

class KpiDashboardItem(BaseModel):
    kpi_id: int
    kpi_name: str
    target: float
    actual: float
    score: float
    weight_score: float
    unit: str
    frequency: str
    status: str
