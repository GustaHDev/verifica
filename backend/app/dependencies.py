from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError

from app.auth.jwt import decodificar_token

_bearer = HTTPBearer()
_bearer_optional = HTTPBearer(auto_error=False)


def get_current_user(
    cred: HTTPAuthorizationCredentials = Depends(_bearer),
) -> str:
    try:
        payload = decodificar_token(cred.credentials)
    except PyJWTError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload["sub"]


def get_optional_user(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer_optional),
) -> str | None:
    if cred is None:
        return None
    try:
        payload = decodificar_token(cred.credentials)
    except PyJWTError:
        return None
    return payload["sub"]
