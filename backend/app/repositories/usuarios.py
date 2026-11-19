from typing import Any

from app.database.supabase_client import supabase
from app.models.usuarios import UsuarioOut

_TABELA = "usuarios"


def obter(user_id: str) -> UsuarioOut | None:
    linhas = (
        supabase.table(_TABELA)
        .select("*")
        .eq("id", user_id)
        .execute()
        .data
    )
    if not linhas:
        return None
    return UsuarioOut.model_validate(linhas[0])


def atualizar(user_id: str, dados: dict[str, Any]) -> UsuarioOut | None:
    linhas = (
        supabase.table(_TABELA)
        .update(dados)
        .eq("id", user_id)
        .execute()
        .data
    )
    if not linhas:
        return None
    return UsuarioOut.model_validate(linhas[0])
