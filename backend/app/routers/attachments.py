import os
import re
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.attachment import Attachment
from app.dependencies import get_current_user
from app.utils.file_handler import save_upload_file, sanitize_filename
from app.config import settings

router = APIRouter(prefix="/attachments", tags=["附件"])


def _path_to_url(stored_path: str) -> str:
    """Convert an absolute stored_path to a URL accessible via /uploads/..."""
    upload_str = str(settings.UPLOAD_DIR)
    if stored_path.startswith(upload_str):
        relative = stored_path[len(upload_str):].lstrip(os.sep)
        return f"/uploads/{relative}"
    return stored_path


@router.post("/upload")
async def upload(file: UploadFile = File(...), related_type: Optional[str] = "weekly_item",
                 related_id: Optional[int] = None,
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    file_info = await save_upload_file(file)
    safe_name = sanitize_filename(file.filename)
    attachment = Attachment(filename=safe_name, stored_path=file_info["stored_path"],
                            file_size=file_info["file_size"], mime_type=file_info["mime_type"],
                            related_type=related_type, related_id=related_id,
                            uploaded_by=current_user.id)
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return {"id": attachment.id, "filename": attachment.filename,
            "file_size": attachment.file_size, "url": _path_to_url(file_info["stored_path"]),
            "message": "上传成功"}

@router.get("")
def list_attachments(related_type: Optional[str] = Query(None), related_id: Optional[int] = Query(None),
                     db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Attachment)
    if related_type: query = query.filter(Attachment.related_type == related_type)
    if related_id: query = query.filter(Attachment.related_id == related_id)
    attachments = query.order_by(Attachment.created_at.desc()).all()
    return [{"id": a.id, "filename": a.filename, "file_size": a.file_size,
             "mime_type": a.mime_type, "url": _path_to_url(a.stored_path),
             "related_type": a.related_type, "related_id": a.related_id,
             "created_at": str(a.created_at) if a.created_at else None} for a in attachments]

@router.get("/{attachment_id}/download")
def download_attachment(attachment_id: int, db: Session = Depends(get_db),
                        current_user: User = Depends(get_current_user)):
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail="附件不存在")
    if not os.path.exists(attachment.stored_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(attachment.stored_path, filename=attachment.filename,
                        media_type=attachment.mime_type or "application/octet-stream")

@router.delete("/{attachment_id}")
def delete_attachment(attachment_id: int, db: Session = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment: raise HTTPException(status_code=404, detail="附件不存在")
    # Only the uploader or admin can delete
    if current_user.role != "admin" and attachment.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除此附件")
    if os.path.exists(attachment.stored_path):
        os.remove(attachment.stored_path)
    db.delete(attachment)
    db.commit()
    return {"message": "删除成功"}
