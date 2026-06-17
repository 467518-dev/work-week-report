from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.export_history import ExportHistory
from app.dependencies import get_current_user
from app.utils.permissions import verify_role
from app.services.excel_service import generate_excel
from app.services.ppt_service import generate_ppt

router = APIRouter(prefix="/export", tags=["导出"])

@router.post("/excel")
def export_excel(year: int, week_number: int, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    try:
        filepath = generate_excel(year, week_number, db)
        record = ExportHistory(export_type="excel", year=year, week_number=week_number,
                               file_path=filepath, created_by=current_user.id)
        db.add(record)
        db.commit()
        db.refresh(record)
        return {"id": record.id, "file_path": filepath, "message": "Excel 生成成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")

@router.post("/ppt")
def export_ppt(year: int, week_number: int, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    try:
        filepath = generate_ppt(year, week_number, db)
        record = ExportHistory(export_type="ppt", year=year, week_number=week_number,
                               file_path=filepath, created_by=current_user.id)
        db.add(record)
        db.commit()
        db.refresh(record)
        return {"id": record.id, "file_path": filepath, "message": "PPT 生成成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")

@router.get("/history")
def export_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.query(ExportHistory).order_by(ExportHistory.created_at.desc()).limit(50).all()
    return [{"id": r.id, "export_type": r.export_type, "year": r.year,
             "week_number": r.week_number, "file_path": r.file_path,
             "created_at": str(r.created_at) if r.created_at else None} for r in records]
