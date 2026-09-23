from datetime import datetime

from pydantic import BaseModel

class UsuarioCreate(BaseModel):
    nome: str
    email: str
    assinante: bool

class UsuarioUpdate(BaseModel):
    nome: str | None = None
    email: str | None = None
    assinante: bool | None = None

class Usuario(UsuarioCreate):
    id: int
    criado_em: datetime