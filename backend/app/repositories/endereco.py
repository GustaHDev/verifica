from typing import Any

from models.endereco import Endereco
from database import supabase

client = supabase

def create_endereco_repository(endereco_data: dict[str, Any], user_id: int) -> Endereco:
    response = (
                client.
                table("endereco").
                insert({**endereco_data,
                        "id_usuario": user_id}).
                execute()
    )
    
    return Endereco.model_validate(response.data[0])

def get_endereco_by_user_id_repository(user_id: int) -> Endereco:
    endereco = (
                client.
                table("endereco").
                select().
                eq("id_usuario", user_id).
                execute()
    )

    return Endereco.model_validate(endereco.data[0])

def update_endereco_repository(user_id: int, data: dict[str, Any]) -> Endereco:
    response = (
                client.
                table("endereco").
                update(data).
                eq("id_usuario", user_id).
                execute()
    )

    return Endereco.model_validate(response.data[0])

def delete_endereco_repository(user_id: int) -> None:
    (
        client.
        table("endereco").
        delete().
        eq("id_usuario", user_id).
        execute()
    )

# def get_enderecos_repository() -> List[Endereco]:
#     enderecos = (
#                 client.
#                 table("endereco").
#                 select().
#                 execute().
#                 data
#     )
# 
#   return [Endereco.model_validate(endereco) for endereco in enderecos]
