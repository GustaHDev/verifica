from datetime import datetime

from pydantic import BaseModel


class AvaliacaoCreate(BaseModel):
    id_usuario: int
    marca: str
    modelo: str
    ano: str
    km: str
    preco: int | None = None
    preco_fipe: int
    preco_sugestao: int
    veredito: str

class AvaliacaoUpdate(BaseModel):
    id_usuario: int | None = None
    marca: str | None = None
    modelo: str | None = None
    ano: str | None = None
    km: str | None = None
    preco: int | None = None
    preco_fipe: int | None = None
    preco_sugestao: int | None = None
    veredito: str | None = None

class Avaliacao(AvaliacaoCreate):
    id: int
    criado_em: datetime