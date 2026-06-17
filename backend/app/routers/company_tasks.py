from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.company_task import CompanyTask
from app.models.group import Group
from app.dependencies import get_current_user
from app.utils.permissions import verify_role

router = APIRouter(prefix="/company-tasks", tags=["公司任务"])

@router.get("")
def list_tasks(year: Optional[int] = Query(None), group_id: Optional[int] = Query(None),
               db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(CompanyTask)
    if year: query = query.filter(CompanyTask.year == year)
    if group_id: query = query.filter(CompanyTask.group_id == group_id)
    if current_user.role == "group_leader":
        query = query.filter(CompanyTask.group_id == current_user.group_id)

    tasks = query.order_by(CompanyTask.sort_order).all()
    result = []
    for t in tasks:
        group = db.query(Group).filter(Group.id == t.group_id).first() if t.group_id else None
        result.append({"id": t.id, "year": t.year, "strategy_level": t.strategy_level,
                       "strategy_map": t.strategy_map, "project_owner": t.project_owner,
                       "assistant": t.assistant, "strategy_code": t.strategy_code,
                       "company_action": t.company_action, "dept_action": t.dept_action,
                       "milestone_output": t.milestone_output,
                       "deadline": str(t.deadline) if t.deadline else None,
                       "responsible_person": t.responsible_person,
                       "task_assistant": t.task_assistant, "status": t.status,
                       "group_id": t.group_id,
                       "group_name": group.name if group else ""})
    return result

@router.post("")
def create_task(data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    task = CompanyTask(**{k: v for k, v in data.items() if hasattr(CompanyTask, k)})
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": task.id, "message": "创建成功"}

@router.put("/{task_id}")
def update_task(task_id: int, data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    task = db.query(CompanyTask).filter(CompanyTask.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="任务不存在")
    for key, value in data.items():
        if hasattr(task, key):
            setattr(task, key, value)
    db.commit()
    return {"message": "更新成功"}

@router.put("/{task_id}/status")
def update_task_status(task_id: int, status: str,
                       db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(CompanyTask).filter(CompanyTask.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="任务不存在")
    if current_user.role == "group_leader" and task.group_id != current_user.group_id:
        raise HTTPException(status_code=403, detail="无权操作")
    task.status = status
    db.commit()
    return {"message": "状态已更新"}

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    task = db.query(CompanyTask).filter(CompanyTask.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="任务不存在")
    db.delete(task)
    db.commit()
    return {"message": "删除成功"}
