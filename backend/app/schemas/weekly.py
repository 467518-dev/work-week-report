from pydantic import BaseModel
from typing import Optional, List
from datetime import date

class WeeklyItemCreate(BaseModel):
    item_number: Optional[int] = None
    category: str = "this_week"
    task_name: str
    action_plan: Optional[str] = None
    output_doc: Optional[str] = None
    time_orientation: Optional[str] = None
    deadline: Optional[str] = None
    responsible_person: Optional[str] = None
    weight: Optional[float] = 0
    self_score: Optional[int] = None
    completion_status: str = "pending"
    incomplete_reason: Optional[str] = None
    remark: Optional[str] = None
    sort_order: Optional[int] = 0

class WeeklyItemResponse(BaseModel):
    id: int
    report_id: int
    item_number: Optional[int] = None
    category: Optional[str] = None
    task_name: str
    action_plan: Optional[str] = None
    output_doc: Optional[str] = None
    time_orientation: Optional[str] = None
    deadline: Optional[str] = None
    responsible_person: Optional[str] = None
    weight: Optional[float] = None
    self_score: Optional[int] = None
    completion_status: Optional[str] = None
    incomplete_reason: Optional[str] = None
    remark: Optional[str] = None
    sort_order: Optional[int] = None

    class Config:
        from_attributes = True

class WeeklyReportCreate(BaseModel):
    group_id: int
    year: int
    week_number: int
    week_label: Optional[str] = None

class WeeklyReportResponse(BaseModel):
    id: int
    group_id: int
    year: int
    week_number: int
    week_label: Optional[str] = None
    status: str
    submitted_by: Optional[int] = None
    submitted_at: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    items: List[WeeklyItemResponse] = []

    class Config:
        from_attributes = True

class WeeklyReportListResponse(BaseModel):
    id: int
    group_id: int
    group_name: Optional[str] = None
    year: int
    week_number: int
    week_label: Optional[str] = None
    status: str
    submitted_by: Optional[int] = None
    submitted_at: Optional[str] = None
    created_at: Optional[str] = None
    item_count: Optional[int] = 0

    class Config:
        from_attributes = True
