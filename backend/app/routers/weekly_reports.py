from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.group import Group
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.schemas.weekly import WeeklyItemCreate, WeeklyReportCreate
from app.dependencies import get_current_user
from app.utils.permissions import verify_role, verify_group_access
from app.utils.date_utils import get_week_label, get_current_year_week

router = APIRouter(prefix="/weekly-reports", tags=["周报"])

@router.get("")
def list_reports(year: Optional[int] = Query(None), week_number: Optional[int] = Query(None),
                 group_id: Optional[int] = Query(None), status: Optional[str] = Query(None),
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(WeeklyReport)
    if year: query = query.filter(WeeklyReport.year == year)
    if week_number: query = query.filter(WeeklyReport.week_number == week_number)
    if group_id: query = query.filter(WeeklyReport.group_id == group_id)
    if status: query = query.filter(WeeklyReport.status == status)
    if current_user.role == "group_leader":
        query = query.filter(WeeklyReport.group_id == current_user.group_id)

    reports = query.order_by(WeeklyReport.year.desc(), WeeklyReport.week_number.desc(), WeeklyReport.group_id).all()
    result = []
    for r in reports:
        group = db.query(Group).filter(Group.id == r.group_id).first()
        result.append({"id": r.id, "group_id": r.group_id, "group_name": group.name if group else "",
                       "year": r.year, "week_number": r.week_number, "week_label": r.week_label,
                       "status": r.status, "submitted_by": r.submitted_by,
                       "submitted_at": str(r.submitted_at) if r.submitted_at else None,
                       "created_at": str(r.created_at) if r.created_at else None,
                       "item_count": len(r.items) if r.items else 0})
    return result

@router.get("/current")
def current_week(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    year, week = get_current_year_week()
    if current_user.role == "admin":
        groups = db.query(Group).order_by(Group.sort_order).all()
        data = []
        for g in groups:
            r = db.query(WeeklyReport).filter(WeeklyReport.group_id == g.id,
                                              WeeklyReport.year == year, WeeklyReport.week_number == week).first()
            data.append({"group_id": g.id, "group_name": g.name,
                         "report_id": r.id if r else None, "status": r.status if r else "none",
                         "item_count": len(r.items) if r and r.items else 0})
        return {"year": year, "week_number": week, "groups": data}
    else:
        gid = current_user.group_id
        r = db.query(WeeklyReport).filter(WeeklyReport.group_id == gid,
                                          WeeklyReport.year == year, WeeklyReport.week_number == week).first()
        return {"year": year, "week_number": week, "report_id": r.id if r else None,
                "status": r.status if r else "none", "group_id": gid}

@router.post("")
def create_report(body: WeeklyReportCreate,
                  db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_group_access(current_user, body.group_id)
    existing = db.query(WeeklyReport).filter(WeeklyReport.group_id == body.group_id,
                                             WeeklyReport.year == body.year,
                                             WeeklyReport.week_number == body.week_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="该周周报已存在")
    report = WeeklyReport(group_id=body.group_id, year=body.year, week_number=body.week_number,
                          week_label=get_week_label(body.year, body.week_number))
    db.add(report)
    db.commit()
    db.refresh(report)

    # Inherit last week's "this_week" items as "last_week" items
    prev_year = body.year if body.week_number > 1 else body.year - 1
    prev_week = body.week_number - 1 if body.week_number > 1 else 52
    prev_report = db.query(WeeklyReport).filter(
        WeeklyReport.group_id == body.group_id,
        WeeklyReport.year == prev_year,
        WeeklyReport.week_number == prev_week
    ).first()
    imported = 0
    if prev_report and prev_report.items:
        prev_items = sorted(prev_report.items, key=lambda x: x.sort_order or 0)
        this_week_items = [i for i in prev_items if i.category == "this_week"]
        for idx, item in enumerate(this_week_items):
            db_item = WeeklyReportItem(
                report_id=report.id, item_number=idx + 1, category="last_week",
                task_name=item.task_name, action_plan=item.action_plan,
                output_doc=item.output_doc, time_orientation=item.time_orientation,
                deadline=item.deadline, responsible_person=item.responsible_person,
                weight=item.weight or 0, self_score=0,
                completion_status="pending", incomplete_reason="",
                remark=item.remark, sort_order=idx
            )
            db.add(db_item)
        db.commit()
        imported = len(this_week_items)

    return {"id": report.id, "imported_count": imported, "message": "创建成功"}

@router.get("/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(WeeklyReport).filter(WeeklyReport.id == report_id).first()
    if not report: raise HTTPException(status_code=404, detail="周报不存在")
    items = sorted(report.items, key=lambda x: x.sort_order or 0) if report.items else []
    return {"id": report.id, "group_id": report.group_id, "year": report.year,
            "week_number": report.week_number, "week_label": report.week_label,
            "status": report.status, "submitted_by": report.submitted_by,
            "submitted_at": str(report.submitted_at) if report.submitted_at else None,
            "created_at": str(report.created_at) if report.created_at else None,
            "items": [{"id": i.id, "report_id": i.report_id, "item_number": i.item_number,
                       "category": i.category, "task_name": i.task_name,
                       "action_plan": i.action_plan, "output_doc": i.output_doc,
                       "time_orientation": i.time_orientation,
                       "deadline": str(i.deadline) if i.deadline else None,
                       "responsible_person": i.responsible_person, "weight": i.weight,
                       "self_score": i.self_score, "completion_status": i.completion_status,
                       "incomplete_reason": i.incomplete_reason, "remark": i.remark,
                       "sort_order": i.sort_order} for i in items]}

@router.put("/{report_id}/items")
def save_items(report_id: int, items: list[WeeklyItemCreate],
               db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(WeeklyReport).filter(WeeklyReport.id == report_id).first()
    if not report: raise HTTPException(status_code=404, detail="周报不存在")
    verify_group_access(current_user, report.group_id)
    if report.status != "draft": raise HTTPException(status_code=400, detail="只有草稿可修改")

    db.query(WeeklyReportItem).filter(WeeklyReportItem.report_id == report_id).delete()
    for i, item in enumerate(items):
        db_item = WeeklyReportItem(report_id=report_id, item_number=i+1, category=item.category,
            task_name=item.task_name, action_plan=item.action_plan, output_doc=item.output_doc,
            time_orientation=item.time_orientation, deadline=item.deadline,
            responsible_person=item.responsible_person, weight=item.weight or 0,
            self_score=item.self_score, completion_status=item.completion_status,
            incomplete_reason=item.incomplete_reason, remark=item.remark, sort_order=i)
        db.add(db_item)
    db.commit()
    return {"message": "保存成功"}

@router.post("/{report_id}/submit")
def submit(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(WeeklyReport).filter(WeeklyReport.id == report_id).first()
    if not report: raise HTTPException(status_code=404, detail="周报不存在")
    verify_group_access(current_user, report.group_id)
    if report.status != "draft": raise HTTPException(status_code=400, detail="只有草稿可提交")
    report.status = "submitted"
    report.submitted_by = current_user.id
    report.submitted_at = datetime.now()
    db.commit()
    return {"message": "提交成功"}

@router.post("/{report_id}/approve")
def approve(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    report = db.query(WeeklyReport).filter(WeeklyReport.id == report_id).first()
    if not report: raise HTTPException(status_code=404, detail="周报不存在")
    if report.status != "submitted": raise HTTPException(status_code=400, detail="只有已提交可审批")
    report.status = "approved"
    db.commit()
    return {"message": "审批通过"}
