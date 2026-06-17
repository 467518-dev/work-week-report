from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.group import Group
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.models.kpi import KpiMonthlyScore, KpiDefinition
from app.dependencies import get_current_user
from app.utils.date_utils import get_current_year_week

router = APIRouter(prefix="/dashboard", tags=["仪表盘"])

@router.get("/summary")
def get_summary(year: Optional[int] = Query(None), week_number: Optional[int] = Query(None),
                db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not year or not week_number:
        year, week_number = get_current_year_week()

    groups = db.query(Group).order_by(Group.sort_order).all()
    total_groups = len(groups)
    submitted = 0
    total_items = 0
    completed_items = 0

    for g in groups:
        report = db.query(WeeklyReport).filter(
            WeeklyReport.group_id == g.id,
            WeeklyReport.year == year,
            WeeklyReport.week_number == week_number
        ).first()
        if report and report.status in ("submitted", "approved"):
            submitted += 1
            if report.items:
                total_items += len(report.items)
                completed = [i for i in report.items if i.completion_status == "completed"]
                completed_items += len(completed)

    return {"year": year, "week_number": week_number,
            "total_groups": total_groups, "submitted_count": submitted,
            "pending_count": total_groups - submitted,
            "completion_rate": round(submitted / total_groups * 100, 1) if total_groups > 0 else 0,
            "total_tasks": total_items, "completed_tasks": completed_items}

@router.get("/kpi-overview")
def kpi_overview(year: Optional[int] = Query(None), month: Optional[int] = Query(None),
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from datetime import date
    today = date.today()
    y = year or today.year
    m = month or today.month

    kpis = db.query(KpiDefinition).order_by(KpiDefinition.sort_order).all()
    scores = db.query(KpiMonthlyScore).filter(
        KpiMonthlyScore.year == y, KpiMonthlyScore.month == m
    ).all()
    score_map = {s.kpi_id: s for s in scores}

    result = []
    for k in kpis:
        s = score_map.get(k.id)
        result.append({"kpi_id": k.id, "kpi_name": k.name, "target": k.target_value,
                       "actual": s.actual_result if s else None,
                       "score": s.score if s else None,
                       "weight_score": s.weight_score if s else None,
                       "unit": k.unit, "frequency": k.frequency,
                       "status": "calculated" if s else "pending"})
    return {"year": y, "month": m, "items": result}

@router.get("/group")
def group_dashboard(group_id: int, year: Optional[int] = Query(None), week_number: Optional[int] = Query(None),
                    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.models.weekly_report import WeeklyReportItem
    if not year or not week_number:
        year, week_number = get_current_year_week()
    if current_user.role == "group_leader" and current_user.group_id != group_id:
        raise HTTPException(status_code=403, detail="无权查看其他小组")
    group = db.query(Group).filter(Group.id == group_id).first()
    report = db.query(WeeklyReport).filter(
        WeeklyReport.group_id == group_id,
        WeeklyReport.year == year,
        WeeklyReport.week_number == week_number
    ).first()
    items = []
    if report and report.items:
        items = sorted(report.items, key=lambda x: x.sort_order or 0)
    total = len(items)
    last_week = [i for i in items if i.category == "last_week"]
    this_week = [i for i in items if i.category == "this_week"]
    completed = [i for i in items if i.completion_status == "completed"]
    in_progress = [i for i in items if i.completion_status == "in_progress"]
    pending = [i for i in items if i.completion_status == "pending"]
    not_started = [i for i in items if i.completion_status == "not_started"]
    scores = [i.self_score for i in items if i.self_score is not None]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0
    completion_rate = round(len(completed) / total * 100, 1) if total > 0 else 0
    return {
        "group_id": group_id, "group_name": group.name if group else "",
        "year": year, "week_number": week_number,
        "report_status": report.status if report else "none",
        "total_items": total,
        "last_week_count": len(last_week), "this_week_count": len(this_week),
        "completed_count": len(completed), "in_progress_count": len(in_progress),
        "pending_count": len(pending), "not_started_count": len(not_started),
        "completion_rate": completion_rate, "avg_self_score": avg_score,
        "items": [{"id": i.id, "category": i.category, "task_name": i.task_name,
                    "responsible_person": i.responsible_person,
                    "completion_status": i.completion_status,
                    "self_score": i.self_score} for i in items]
    }

@router.get("/trend")
def get_trend(months: int = 6, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from datetime import date, timedelta
    today = date.today()
    data = []
    for i in range(months - 1, -1, -1):
        d = today.replace(day=1) - timedelta(days=30 * i)
        y, m = d.year, d.month
        scores = db.query(KpiMonthlyScore).filter(
            KpiMonthlyScore.year == y, KpiMonthlyScore.month == m
        ).all()
        avg = sum(s.score or 0 for s in scores) / len(scores) if scores else 0
        data.append({"year": y, "month": m, "label": f"{y}-{m:02d}", "avg_score": round(avg, 1)})
    return data
