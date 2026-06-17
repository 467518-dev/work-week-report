from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.models.group import Group
from app.models.kpi import KpiMonthlyScore, KpiDefinition
from app.dependencies import get_current_user
from app.utils.permissions import verify_role
from app.utils.date_utils import get_weeks_in_month

router = APIRouter(prefix="/monthly", tags=["月汇总"])

@router.get("/summary")
def monthly_summary(year: int, month: int, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    weeks = get_weeks_in_month(year, month)
    groups = db.query(Group).order_by(Group.sort_order).all()

    group_data = []
    total_completion = 0
    for g in groups:
        reports = db.query(WeeklyReport).filter(
            WeeklyReport.group_id == g.id,
            WeeklyReport.year == year,
            WeeklyReport.week_number.in_(weeks)
        ).all()
        total_items = 0
        completed_items = 0
        for r in reports:
            if r.items:
                total_items += len(r.items)
                completed_items += len([i for i in r.items if i.completion_status == "completed"])
        rate = round(completed_items / total_items * 100, 1) if total_items > 0 else 0
        group_data.append({"group_id": g.id, "group_name": g.name,
                           "total_items": total_items, "completed_items": completed_items,
                           "completion_rate": rate, "report_count": len(reports)})
        total_completion += rate

    avg_completion = round(total_completion / len(groups), 1) if groups else 0

    kpi_scores = db.query(KpiMonthlyScore).filter(
        KpiMonthlyScore.year == year, KpiMonthlyScore.month == month
    ).all()
    total_weight_score = sum(s.weight_score or 0 for s in kpi_scores)

    return {"year": year, "month": month, "weeks": weeks,
            "groups": group_data,
            "avg_completion_rate": avg_completion,
            "kpi_count": len(kpi_scores),
            "total_kpi_weight_score": round(total_weight_score, 2)}
