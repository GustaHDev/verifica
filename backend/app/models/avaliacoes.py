from datetime import datetime

from pydantic import BaseModel


class AvaliacaoBase(BaseModel):
    marca: str
    modelo: str
    ano: int
    km: int
    condicao: str
    preco: float | None = None


class AvaliacaoCreate(AvaliacaoBase):
    pass


class AvaliacaoOut(AvaliacaoBase):
    id: str
    preco_fipe: float
    preco_ajustado: float
    veredito: str
    criado_em: datetime


class Avaliacao(AvaliacaoOut):
    user_id: str | None = None
    idempotency_key: str
