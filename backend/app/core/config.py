import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    API_SECRET_TOKEN: str = os.getenv("API_SECRET_TOKEN", "")
    SYNC_API_TOKEN: str = os.getenv("SYNC_API_TOKEN", "")
    ALLOWED_ORIGINS: str = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000"
    )

    # Meta WhatsApp Cloud API
    META_VERIFY_TOKEN: str = os.getenv("META_VERIFY_TOKEN", "")
    META_ACCESS_TOKEN: str = os.getenv("META_ACCESS_TOKEN", "")
    META_PHONE_NUMBER_ID: str = os.getenv("META_PHONE_NUMBER_ID", "")
    META_API_VERSION: str = os.getenv("META_API_VERSION", "v20.0")

    SQLITE_DB_PATH: str = os.getenv(
        "SQLITE_DB_PATH",
        str(Path(__file__).resolve().parent.parent.parent / "finanzas_sync.db")
    )


settings = Settings()
