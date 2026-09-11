from datetime import datetime

from pydantic import BaseModel

class Usuario(BaseModel):
    id: int
    nome: str
    email: str
    cidade: str
    estado: str
    plano: bool
    criado_em: datetime