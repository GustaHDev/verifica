from datetime import datetime

from pydantic import BaseModel

class UsuarioBase(BaseModel):
    nome: str
    assinante: bool

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioUpdate(BaseModel):
    nome: str | None = None

class Usuario(UsuarioCreate):
    id: int
    criado_em: datetime