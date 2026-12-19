import secrets
from fastapi import Header, HTTPException, status
from app.core.config import settings


def _validar_bearer(authorization: str | None, expected_token: str, env_name: str) -> None:
    if not expected_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{env_name} no está configurado en el servidor"
        )

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta el header Authorization"
        )

    partes = authorization.split(" ", 1)
    if len(partes) != 2 or partes[0].lower() != "bearer" or not partes[1].strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato inválido. Usar 'Bearer <token>'"
        )

    if not secrets.compare_digest(partes[1].strip(), expected_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autorización inválido"
        )


def verificar_token(authorization: str | None = Header(default=None)):
    _validar_bearer(authorization, settings.API_SECRET_TOKEN, "API_SECRET_TOKEN")


def verificar_sync_token(authorization: str | None = Header(default=None)):
    expected = settings.SYNC_API_TOKEN or settings.API_SECRET_TOKEN
    env_name = "SYNC_API_TOKEN" if settings.SYNC_API_TOKEN else "API_SECRET_TOKEN"
    _validar_bearer(authorization, expected, env_name)
