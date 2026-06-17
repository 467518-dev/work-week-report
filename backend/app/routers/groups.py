from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.group import Group
from app.dependencies import get_current_user
from app.utils.permissions import verify_role

router = APIRouter(prefix="/groups", tags=["组管理"])

@router.get("")
def list_groups(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    groups = db.query(Group).order_by(Group.sort_order).all()
    return [{"id": g.id, "name": g.name, "name_en": g.name_en,
             "sort_order": g.sort_order, "leader_id": g.leader_id} for g in groups]

@router.post("")
def create_group(name: str, name_en: str, sort_order: int = 0,
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    group = Group(name=name, name_en=name_en, sort_order=sort_order)
    db.add(group)
    db.commit()
    db.refresh(group)
    return {"id": group.id, "message": "创建成功"}

@router.put("/{group_id}")
def update_group(group_id: int, name: str = None, name_en: str = None, sort_order: int = None,
                 leader_id: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    group = db.query(Group).filter(Group.id == group_id).first()
    if name: group.name = name
    if name_en: group.name_en = name_en
    if sort_order is not None: group.sort_order = sort_order
    if leader_id is not None: group.leader_id = leader_id
    db.commit()
    return {"message": "更新成功"}

@router.delete("/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    group = db.query(Group).filter(Group.id == group_id).first()
    db.delete(group)
    db.commit()
    return {"message": "删除成功"}
