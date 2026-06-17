from pydantic import BaseModel
from typing import Optional

class CompanyTaskCreate(BaseModel):
    year: int
    strategy_level: Optional[str] = None
    strategy_map: Optional[str] = None
    project_owner: Optional[str] = None
    assistant: Optional[str] = None
    strategy_code: Optional[str] = None
    company_action: Optional[str] = None
    dept_action: Optional[str] = None
    milestone_output: Optional[str] = None
    deadline: Optional[str] = None
    responsible_person: Optional[str] = None
    task_assistant: Optional[str] = None
    status: str = "pending"
    group_id: Optional[int] = None
    sort_order: Optional[int] = 0

class CompanyTaskUpdate(BaseModel):
    strategy_level: Optional[str] = None
    strategy_map: Optional[str] = None
    project_owner: Optional[str] = None
    assistant: Optional[str] = None
    strategy_code: Optional[str] = None
    company_action: Optional[str] = None
    dept_action: Optional[str] = None
    milestone_output: Optional[str] = None
    deadline: Optional[str] = None
    responsible_person: Optional[str] = None
    task_assistant: Optional[str] = None
    status: Optional[str] = None
    group_id: Optional[int] = None
    sort_order: Optional[int] = None

class CompanyTaskResponse(BaseModel):
    id: int
    year: int
    strategy_level: Optional[str] = None
    strategy_map: Optional[str] = None
    project_owner: Optional[str] = None
    assistant: Optional[str] = None
    strategy_code: Optional[str] = None
    company_action: Optional[str] = None
    dept_action: Optional[str] = None
    milestone_output: Optional[str] = None
    deadline: Optional[str] = None
    responsible_person: Optional[str] = None
    task_assistant: Optional[str] = None
    status: Optional[str] = None
    group_id: Optional[int] = None
    sort_order: Optional[int] = None

    class Config:
        from_attributes = True
