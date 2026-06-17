from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.services.auth_service import get_password_hash
from app.dependencies import get_current_user
from app.utils.permissions import verify_role

router = APIRouter(prefix="/users", tags=["用户管理"])

@router.get("")
def list_users(skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
               db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    users = db.query(User).offset(skip).limit(limit).all()
    total = db.query(User).count()
    return {"total": total, "items": [{"id": u.id, "username": u.username, "display_name": u.display_name,
             "role": u.role, "group_id": u.group_id, "is_active": u.is_active,
             "email": u.email,
             "created_at": str(u.created_at) if u.created_at else None} for u in users]}

@router.post("")
def create_user(req: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(username=req.username, password_hash=get_password_hash(req.password),
                display_name=req.display_name, role=req.role, group_id=req.group_id, email=req.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "message": "创建成功"}

@router.put("/{user_id}")
def update_user(user_id: int, req: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    update_data = req.model_dump(exclude_unset=True)
    if "password" in update_data and update_data["password"]:
        update_data["password_hash"] = get_password_hash(update_data.pop("password"))
    if "password" in update_data:
        update_data.pop("password")
    for key, value in update_data.items():
        setattr(user, key, value)
    db.commit()
    return {"message": "更新成功"}

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.is_active = False
    db.commit()
    return {"message": "已禁用"}
