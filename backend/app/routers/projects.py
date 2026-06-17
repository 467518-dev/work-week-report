from datetime import date as date_type
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectStatusReport
from app.schemas.project import ProjectCreate, ProjectUpdate, StatusReportCreate
from app.dependencies import get_current_user
from app.utils.permissions import verify_role

router = APIRouter(prefix="/projects", tags=["项目管理"])


def _parse_date(value):
    """Parse a date string (YYYY-MM-DD) into a Python date object."""
    if value is None:
        return None
    if isinstance(value, date_type):
        return value
    try:
        return date_type.fromisoformat(str(value))
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail=f"无效的日期格式: {value}，请使用 YYYY-MM-DD")


@router.get("")
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    projects = db.query(Project).order_by(Project.status, Project.id.desc()).all()
    result = []
    for p in projects:
        manager = db.query(User).filter(User.id == p.manager_id).first() if p.manager_id else None
        result.append({
            "id": p.id, "name": p.name,
            "start_date": str(p.start_date) if p.start_date else None,
            "end_date": str(p.end_date) if p.end_date else None,
            "description": p.description, "status": p.status,
            "progress_status": p.progress_status or "normal",
            "delay_days": p.delay_days or 0,
            "manager_id": p.manager_id,
            "manager_name": manager.display_name if manager else None,
        })
    return result

@router.post("")
def create_project(data: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["admin", "project_manager"]:
        raise HTTPException(status_code=403, detail="权限不足")
    project = Project(
        name=data.name,
        start_date=_parse_date(data.start_date),
        end_date=_parse_date(data.end_date),
        description=data.description,
        status=data.status,
        progress_status=data.progress_status,
        delay_days=data.delay_days if data.progress_status == "delayed" else 0,
        manager_id=data.manager_id or current_user.id
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return {"id": project.id, "message": "创建成功"}

@router.post("/batch-import")
def batch_import(data: list[dict], db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Batch import projects from a list of dicts."""
    if current_user.role not in ["admin", "project_manager"]:
        raise HTTPException(status_code=403, detail="权限不足")
    if not data:
        raise HTTPException(status_code=400, detail="导入数据不能为空")

    valid_progress = {"normal", "delayed", "paused"}
    valid_status = {"active", "completed", "on_hold"}
    created = 0
    skipped = 0
    errors = []

    for i, item in enumerate(data):
        name = item.get("name", "").strip()
        if not name:
            errors.append(f"第{i+1}行：项目名称不能为空")
            skipped += 1
            continue

        existing = db.query(Project).filter(Project.name == name).first()
        if existing:
            errors.append(f"第{i+1}行：项目「{name}」已存在")
            skipped += 1
            continue

        progress_status = item.get("progress_status", "normal")
        if progress_status not in valid_progress:
            progress_status = "normal"
        delay_days = int(item.get("delay_days", 0) or 0)
        if progress_status != "delayed":
            delay_days = 0

        status = item.get("status", "active")
        if status not in valid_status:
            status = "active"

        manager_id = item.get("manager_id") or current_user.id

        project = Project(
            name=name,
            start_date=_parse_date(item.get("start_date")),
            end_date=_parse_date(item.get("end_date")),
            description=item.get("description", ""),
            status=status,
            progress_status=progress_status,
            delay_days=delay_days,
            manager_id=manager_id,
        )
        db.add(project)
        created += 1

    db.commit()
    return {"created": created, "skipped": skipped, "errors": errors, "message": f"导入完成：成功 {created} 项，跳过 {skipped} 项"}

@router.post("/import-excel")
async def import_excel(file: UploadFile = File(...), db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    """Import projects from an Excel file (.xlsx)."""
    if current_user.role not in ["admin", "project_manager"]:
        raise HTTPException(status_code=403, detail="权限不足")

    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename else ""
    if ext not in ("xlsx", "xls"):
        raise HTTPException(status_code=400, detail="仅支持 .xlsx / .xls 格式")

    try:
        from openpyxl import load_workbook
    except ImportError:
        raise HTTPException(status_code=500, detail="服务器缺少 openpyxl 库")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件不能超过 5MB")

    import tempfile, os
    tmp = tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False)
    tmp.write(content)
    tmp.close()

    try:
        wb = load_workbook(tmp.name, read_only=True)
        ws = wb.active
        rows = list(ws.iter_rows(min_row=2, values_only=True))
        wb.close()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"读取 Excel 失败: {str(e)}")
    finally:
        os.unlink(tmp.name)

    items = []
    for row in rows:
        if not row or not row[0]:
            continue
        item = {
            "name": str(row[0] or "").strip(),
            "start_date": str(row[1])[:10] if row[1] else None,
            "end_date": str(row[2])[:10] if row[2] else None,
            "description": str(row[3] or "").strip(),
            "status": str(row[4] or "active").strip(),
            "progress_status": str(row[5] or "normal").strip(),
            "delay_days": int(row[6] or 0),
        }
        items.append(item)

    return _do_batch_import(items, db, current_user)


def _do_batch_import(items: list, db: Session, current_user: User):
    valid_progress = {"normal", "delayed", "paused"}
    valid_status = {"active", "completed", "on_hold"}
    created = 0
    skipped = 0
    errors = []

    for i, item in enumerate(items):
        name = item.get("name", "").strip()
        if not name:
            errors.append(f"第{i+1}行：项目名称不能为空")
            skipped += 1
            continue

        existing = db.query(Project).filter(Project.name == name).first()
        if existing:
            errors.append(f"第{i+1}行：项目「{name}」已存在")
            skipped += 1
            continue

        progress_status = item.get("progress_status", "normal")
        if progress_status not in valid_progress:
            progress_status = "normal"
        delay_days = int(item.get("delay_days", 0) or 0)
        if progress_status != "delayed":
            delay_days = 0

        status = item.get("status", "active")
        if status not in valid_status:
            status = "active"

        project = Project(
            name=name,
            start_date=_parse_date(item.get("start_date")),
            end_date=_parse_date(item.get("end_date")),
            description=item.get("description", ""),
            status=status,
            progress_status=progress_status,
            delay_days=delay_days,
            manager_id=current_user.id,
        )
        db.add(project)
        created += 1

    db.commit()
    return {"created": created, "skipped": skipped, "errors": errors, "message": f"导入完成：成功 {created} 项，跳过 {skipped} 项"}

@router.put("/{project_id}")
def update_project(project_id: int, data: ProjectUpdate, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="项目不存在")
    update_data = data.model_dump(exclude_unset=True)
    if "start_date" in update_data:
        update_data["start_date"] = _parse_date(update_data["start_date"])
    if "end_date" in update_data:
        update_data["end_date"] = _parse_date(update_data["end_date"])
    new_progress = update_data.get("progress_status", project.progress_status)
    if new_progress != "delayed":
        update_data["delay_days"] = 0
    for key, value in update_data.items():
        setattr(project, key, value)
    project.updated_at = datetime.now()
    db.commit()
    return {"message": "更新成功"}

@router.get("/status-reports")
def list_status_reports(year: Optional[int] = Query(None), week_number: Optional[int] = Query(None),
                        project_id: Optional[int] = Query(None),
                        db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(ProjectStatusReport)
    if year: query = query.filter(ProjectStatusReport.year == year)
    if week_number: query = query.filter(ProjectStatusReport.week_number == week_number)
    if project_id: query = query.filter(ProjectStatusReport.project_id == project_id)

    reports = query.all()
    result = []
    for r in reports:
        project = db.query(Project).filter(Project.id == r.project_id).first()
        manager = db.query(User).filter(User.id == project.manager_id).first() if project and project.manager_id else None
        result.append({"id": r.id, "project_id": r.project_id,
                       "project_name": project.name if project else "",
                       "manager_name": manager.display_name if manager else None,
                       "year": r.year, "week_number": r.week_number,
                       "completed_count": r.completed_count,
                       "in_progress_count": r.in_progress_count,
                       "pending_count": r.pending_count,
                       "status_description": r.status_description,
                       "screenshot_path": r.screenshot_path,
                       "created_at": str(r.created_at) if r.created_at else None})
    return result

@router.post("/{project_id}/status-reports")
def create_status_report(project_id: int, data: StatusReportCreate, db: Session = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="项目不存在")

    report = ProjectStatusReport(project_id=project_id, year=data.year,
                                 week_number=data.week_number,
                                 completed_count=data.completed_count,
                                 in_progress_count=data.in_progress_count,
                                 pending_count=data.pending_count,
                                 status_description=data.status_description,
                                 created_by=current_user.id)
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"id": report.id, "message": "创建成功"}

@router.put("/status-reports/{report_id}")
def update_status_report(report_id: int, data: dict, db: Session = Depends(get_db),
                         current_user: User = Depends(get_current_user)):
    report = db.query(ProjectStatusReport).filter(ProjectStatusReport.id == report_id).first()
    if not report: raise HTTPException(status_code=404, detail="状态报告不存在")
    edit_fields = {"completed_count", "in_progress_count", "pending_count",
                   "status_description", "screenshot_path"}
    for key, value in data.items():
        if key in edit_fields:
            setattr(report, key, value)
    db.commit()
    return {"message": "更新成功"}
