from typing import Any

from app.database.supabase_client import supabase
from app.errors import ChaveIdempotenciaDuplicada
from app.models.avaliacoes import Avaliacao

_TABELA = "avaliacoes"


def inserir(linha: dict[str, Any]) -> Avaliacao:
    try:
        dados = (
            supabase.table(_TABELA)
            .insert(linha)
            .execute()
            .data[0]
        )
    except Exception as exc:
        if getattr(exc, "code", None) == "23505":
            raise ChaveIdempotenciaDuplicada from exc
        raise
    return Avaliacao.model_validate(dados)


def obter(avaliacao_id: str, user_id: str | None) -> Avaliacao | None:
    query = supabase.table(_TABELA).select("*").eq("id", avaliacao_id)
    if user_id:
        query = query.eq("user_id", user_id)
    linhas = query.limit(1).execute().data
    if not linhas:
        return None
    return Avaliacao.model_validate(linhas[0])


def obter_por_chave(user_id: str, idempotency_key: str) -> Avaliacao | None:
    linhas = (
        supabase.table(_TABELA)
        .select("*")
        .eq("user_id", user_id)
        .eq("idempotency_key", idempotency_key)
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
