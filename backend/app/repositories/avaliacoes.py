from typing import Any, List

from database import supabase
from models import Avaliacao


client = supabase

async def create_avaliacao_repository(avaliacao_data: dict[str, Any]) -> Avaliacao:
    response = client.table("avaliacoes").insert(avaliacao_data).execute()
    return Avaliacao.model_validate(response.data[0])

async def get_avaliacao_by_id_repository(id: int) -> Avaliacao:
    return Avaliacao.model_validate(client.table("avaliacoes").select().eq("id", id).execute())

async def get_avaliacoes_by_user_id_repository(user_id: int) -> List[Avaliacao]:
    return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().eq("id_usuario", user_id).execute().data]

async def get_avaliacoes_by_modelo_repository(modelo: str) -> List[Avaliacao]:
    return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().eq("modelo", modelo).execute().data]

async def get_avaliacoes_by_preco_range_repository(min_preco: int, max_preco: int) -> List[Avaliacao]:
    return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().gte("preco_sugestao", min_preco).lte("preco_sugestao", max_preco).execute().data]

async def get_avaliacoes_repository() -> List[Avaliacao]:
    return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().execute().data]

async def update_avaliacao_repository(id: int, data: dict[str, Any]) -> Avaliacao:
    response = client.table("avaliacoes").update(data).eq("id", id).execute()
    return Avaliacao.model_validate(response.data[0])

async def delete_avaliacao_repository(id: int) -> None:
    client.table("avaliacoes").delete().eq("id", id).execute()