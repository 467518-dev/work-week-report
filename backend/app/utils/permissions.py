from fastapi import HTTPException, status
from app.models.user import User


def verify_role(user: User, *roles: str):
    if user.role not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="权限不足")


def verify_group_access(user: User, group_id: int):
    if user.role == "admin":
        return True
    if user.role == "group_leader" and user.group_id == group_id:
        return True
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权操作该组数据")


def verify_self_or_admin(user: User, target_user_id: int):
    if user.role == "admin" or user.id == target_user_id:
        return True
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权操作")
