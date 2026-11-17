from typing import Any, List

from database import supabase
from models import Avaliacao


client = supabase

def create_avaliacao_repository(avaliacao_data: dict[str, Any], user_id: int) -> Avaliacao:
    response = (
                client.
                table("avaliacoes").
                insert({**avaliacao_data, 
                        "id_usuario": user_id}).
                execute()
    )
    
    return Avaliacao.model_validate(response.data[0])

def get_avaliacao_repository(id: int, user_id: int) -> Avaliacao:
    response = (
                client.
                table("avaliacoes").
                select().
                eq("id", id).
                eq("id_usuario", user_id).
                execute()
    )
    
    return Avaliacao.model_validate(response.data[0])

def get_avaliacoes_repository(user_id: int) -> List[Avaliacao]:
    response = (
                client.
                table("avaliacoes").
                select().
                eq("id_usuario", user_id).
                execute()
    )
    
    return [Avaliacao.model_validate(avaliacao) for avaliacao in response.data]

def delete_avaliacao_repository(id: int, user_id: int) -> None:
    (
    client.
     table("avaliacoes").
     delete().
     eq("id", id).
     eq("id_usuario", user_id).
     execute()
     )

# OPÇÕES DE FILTRO NO FUTURO
# def get_avaliacoes_by_modelo_repository(modelo: str) -> List[Avaliacao]:
#     return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().eq("modelo", modelo).execute().data]

# def get_avaliacoes_by_preco_range_repository(min_preco: int, max_preco: int) -> List[Avaliacao]:
#     return [Avaliacao.model_validate(avaliacao) for avaliacao in client.table("avaliacoes").select().gte("preco_sugestao", min_preco).lte("preco_sugestao", max_preco).execute().data]