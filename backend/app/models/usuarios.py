from datetime import datetime

from pydantic import BaseModel

class UsuarioCreate(BaseModel):
    nome: str
    email: str
    cidade: str
    estado: str
    assinante: bool

class UsuarioUpdate(BaseModel):
    nome: str | None = None
    email: str | None = None
    cidade: str | None = None
    estado: str | None = None
    assinante: bool | None = None

class Usuario(UsuarioCreate):
    id: int
    criado_em: datetime