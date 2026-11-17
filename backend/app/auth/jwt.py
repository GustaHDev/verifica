import jwt
from jwt import PyJWKClient
from app.config import settings

_ISSUER = f"{settings.supabase_url.rstrip('/')}/auth/v1"
_jwks = PyJWKClient(f"{_ISSUER}/.well-known/jwks.json", cache_keys=True)

def decodificar_token(token: bytes) -> dict:
    chave = _jwks.get_signing_key_from_jwt(token)
    return jwt.decode(
        token,
        chave.key,
        algorithms=["ES256", "RS256"],
        audience="authenticated",
        issuer=_ISSUER,
        options={"require": ["exp", "sub"]},
    )