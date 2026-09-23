from datetime import datetime

from pydantic import BaseModel

class EnderecoCreate(BaseModel):
    id_usuario: int
    cep: str
    rua: str
    numero: str
    bairro: str
    cidade: str
    estado: str
    pais: str
    complemento: str | None = None

class EnderecoUpdate(BaseModel):
    id_usuario: int | None = None
    rua: str | None = None
    numero: str | None = None
    bairro: str | None = None
    cidade: str | None = None
    estado: str | None = None
    pais: str | None = None
    complemento: str | None = None

class Endereco(EnderecoCreate):
    id: int
    criado_em: datetime