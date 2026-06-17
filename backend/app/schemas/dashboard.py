from pydantic import BaseModel
from typing import Optional

class DashboardSummary(BaseModel):
    total_groups: int
    submitted_count: int
    pending_count: int
    completion_rate: float
    total_tasks: int
    completed_tasks: int
