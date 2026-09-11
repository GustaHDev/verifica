from datetime import datetime

from pydantic import BaseModel


class avaliacoes(BaseModel):
    id: int
    id_usuario: int
    marca: str
    modelo: str
    ano: str
    km: str
    preco: int | None = None
    preco_fipe: int
    preco_sugestao: int
    veredito: str
    criado_em: datetime