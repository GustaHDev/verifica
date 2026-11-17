from datetime import datetime

from pydantic import BaseModel


class AvaliacaoBase(BaseModel):
    marca: str
    modelo: str
    ano: str
    km: str
    preco: int | None = None

class AvaliacaoCreate(AvaliacaoBase):
    pass

class AvaliacaoOutput(AvaliacaoBase):
    id: int
    preco_fipe: float
    preco_sugerido: float
    veredito: str
    criado_em : datetime

class Avaliacao(AvaliacaoOutput):
    id_usuario: int