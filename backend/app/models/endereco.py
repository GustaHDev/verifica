from datetime import datetime

from pydantic import BaseModel

class EnderecoBase(BaseModel):
    cep: str
    numero: str
    complemento: str | None = None


class EnderecoCreate(EnderecoBase):
    pass

class EnderecoUpdate(BaseModel):
    cep: str | None = None
    numero: str  | None = None
    complemento: str | None = None

class EnderecoOutput(EnderecoBase):
    id: int    
    rua: str
    bairro: str
    cidade: str
    estado: str
    criado_em: datetime

class Endereco(EnderecoOutput):
    id_usuario: int