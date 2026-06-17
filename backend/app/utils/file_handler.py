import os
import re
import uuid
from datetime import datetime
from fastapi import UploadFile
from app.config import settings

ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.zip', '.rar'}


def sanitize_filename(filename: str) -> str:
    """Remove path components and dangerous characters from filename."""
    if not filename:
        return "unnamed"
    # Strip directory path
    filename = os.path.basename(filename)
    # Remove control characters and null bytes
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)
    # Remove potential path traversal
    filename = filename.replace('..', '').replace('/', '').replace('\\', '')
    # Limit length
    if len(filename) > 200:
        name, ext = os.path.splitext(filename)
        filename = name[:200 - len(ext)] + ext
    return filename


async def save_upload_file(file: UploadFile, sub_dir: str = "attachments") -> dict:
    ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"不支持的文件类型: {ext}")

    unique_name = f"{uuid.uuid4().hex}{ext}"
    date_path = datetime.now().strftime("%Y/%m/%d")
    save_dir = os.path.join(str(settings.UPLOAD_DIR), sub_dir, date_path)
    os.makedirs(save_dir, exist_ok=True)

    save_path = os.path.join(save_dir, unique_name)

    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise ValueError(f"文件过大, 最大允许 {settings.MAX_UPLOAD_SIZE // 1024 // 1024}MB")

    with open(save_path, "wb") as f:
        f.write(content)

    return {
        "filename": sanitize_filename(file.filename),
        "stored_path": save_path,
        "file_size": len(content),
        "mime_type": file.content_type or "application/octet-stream",
    }
