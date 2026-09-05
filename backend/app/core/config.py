import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env desde la raíz del proyecto backend
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings:
    # Token para verificar el Webhook en el portal de Meta for Developers
    META_VERIFY_TOKEN: str = os.getenv("META_VERIFY_TOKEN", "REDACTED_TOKEN")
    
    # Token de Acceso Permanente generado en Meta Developers / Sistema
    PERMANENT_SYSTEM_TOKEN: str = "REDACTED_META_TOKEN"
    _env_token: str = os.getenv("META_ACCESS_TOKEN", "")
    META_ACCESS_TOKEN: str = PERMANENT_SYSTEM_TOKEN if (not _env_token or _env_token.startswith("EAAps")) else _env_token
    
    # ID del número de teléfono desde el que Meta envía los WhatsApp
    META_PHONE_NUMBER_ID: str = os.getenv("META_PHONE_NUMBER_ID", "REDACTED_PHONE_ID")
    
    # Versión de la API de Meta Graph
    META_API_VERSION: str = os.getenv("META_API_VERSION", "v20.0")
    
    # Token de seguridad para la sincronización con iOS
    SYNC_API_TOKEN: str = os.getenv("SYNC_API_TOKEN", "REDACTED_TOKEN")
    
    # Base de datos SQLite local para persistencia e idempotencia
    SQLITE_DB_PATH: str = os.getenv(
        "SQLITE_DB_PATH",
        str(Path(__file__).resolve().parent.parent.parent / "finanzas_sync.db")
    )

settings = Settings()
