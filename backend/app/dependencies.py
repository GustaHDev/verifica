# app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError
from app.auth.jwt import decodificar_token

_bearer = HTTPBearer()

def get_current_user(cred: HTTPAuthorizationCredentials = Depends(_bearer)) -> str:
    try:
        payload = decodificar_token(cred.credentials.encode())
    except PyJWTError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload["sub"]