from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class Plano(str, Enum):
    free = "free"
    premium = "premium"


class UsuarioOut(BaseModel):
    id: str
    nome: str | None = None
    plano: Plano
    criado_em: datetime


class UsuarioUpdate(BaseModel):
    nome: str
