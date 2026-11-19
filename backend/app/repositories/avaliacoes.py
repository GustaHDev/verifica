from typing import Any

from app.database.supabase_client import supabase
from app.models.avaliacoes import Avaliacao

_TABELA = "avaliacoes"


def inserir(linha: dict[str, Any]) -> Avaliacao:
    dados = (
        supabase.table(_TABELA)
        .insert(linha)
        .execute()
        .data[0]
    )
    return Avaliacao.model_validate(dados)


def obter(avaliacao_id: str, user_id: str) -> Avaliacao | None:
    linhas = (
        supabase.table(_TABELA)
        .select("*")
        .eq("id", avaliacao_id)
        .eq("user_id", user_id)
        .limit(1)
        .execute()
        .data
    )
    if not linhas:
        return None
    return Avaliacao.model_validate(linhas[0])


def listar_por_usuario(user_id: str) -> list[Avaliacao]:
    linhas = (
        supabase.table(_TABELA)
        .select("*")
        .eq("user_id", user_id)
        .order("criado_em", desc=True)
        .execute()
        .data
    )
    return [Avaliacao.model_validate(l) for l in linhas]
