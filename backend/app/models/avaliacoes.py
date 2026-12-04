import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

_ANO_MIN = 1980
_ANO_MAX = datetime.now().year + 1
_KM_MAX = 999_999
_CONDICAO_MAX = 1000

_INJECTION_RE = re.compile(
    r"ignore\s+(previous|above|all|prior|earlier)"
    r"|you\s+are\s+(now|a\s)"
    r"|(system|original)\s+(prompt|instruction|message)"
    r"|forget\s+(your|all|previous)"
    r"|disregard\s+(previous|above|all|prior)"
    r"|\[/?RESULTADO\]"
    r"|<\s*/?\s*(system|assistant|user)\s*>",
    re.IGNORECASE,
)


class AvaliacaoBase(BaseModel):
    marca: str = Field(min_length=1, max_length=50)
    modelo: str = Field(min_length=1, max_length=80)
    ano: int = Field(ge=_ANO_MIN, le=_ANO_MAX)
    km: int = Field(ge=0, le=_KM_MAX)
    condicao: str = Field(min_length=1, max_length=_CONDICAO_MAX)
    preco: float | None = Field(default=None, gt=0)

    @field_validator("marca", "modelo", "condicao", mode="before")
    @classmethod
    def strip_strings(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("condicao")
    @classmethod
    def rejeitar_injection(cls, v: str) -> str:
        if _INJECTION_RE.search(v):
            raise ValueError(
                "O campo condição deve descrever apenas o estado do veículo."
            )
        return v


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
