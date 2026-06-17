from pydantic import BaseModel, field_validator
from typing import Optional

class ProjectCreate(BaseModel):
    name: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    status: str = "active"
    progress_status: str = "normal"  # normal / delayed / paused
    delay_days: int = 0
    manager_id: Optional[int] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    progress_status: Optional[str] = None
    delay_days: Optional[int] = None
    manager_id: Optional[int] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    progress_status: Optional[str] = None
    delay_days: Optional[int] = None
    manager_id: Optional[int] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True

class StatusReportCreate(BaseModel):
    project_id: int
    year: int
    week_number: int
    completed_count: int = 0
    in_progress_count: int = 0
    pending_count: int = 0
    status_description: Optional[str] = None

class StatusReportResponse(BaseModel):
    id: int
    project_id: int
    year: int
    week_number: int
    completed_count: Optional[int] = None
    in_progress_count: Optional[int] = None
    pending_count: Optional[int] = None
    status_description: Optional[str] = None
    screenshot_path: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
