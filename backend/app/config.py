import os
import warnings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

_DEFAULT_SECRET_KEY = "weekly-report-secret-key-change-in-production"


class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", _DEFAULT_SECRET_KEY)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 8

    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/data/weekly_report.db")

    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024

    EXPORT_DIR: Path = BASE_DIR / "exports"
    PPT_TEMPLATE_PATH: Path = Path(os.getenv("PPT_TEMPLATE_PATH", str(BASE_DIR / "templates" / "项目状态报告.pptx")))

    SUBMISSION_DAY: int = 4

    # CORS allowed origins - override in production via env var (comma-separated)
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

    @property
    def is_default_secret(self) -> bool:
        return self.SECRET_KEY == _DEFAULT_SECRET_KEY


settings = Settings()

if settings.is_default_secret:
    warnings.warn(
        "SECRET_KEY is using default value. Set SECRET_KEY env var for production!",
        stacklevel=2,
    )
