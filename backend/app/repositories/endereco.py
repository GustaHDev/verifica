from typing import Any, List

from models.endereco import Endereco
from database import supabase

client = supabase

def create_endereco_repository(endereco_data: dict[str, Any]) -> Endereco:
    response = client.table("endereco").insert(endereco_data).execute()
    return Endereco.model_validate(response.data[0])

def get_endereco_by_id_repository(id: int) -> Endereco | None:
    endereco = client.table("endereco").select().eq("id", id).execute()

    if not endereco.data:
        return None
    return Endereco.model_validate(endereco.data[0])

def get_endereco_by_user_id_repository(user_id: int) -> Endereco | None:
    endereco = client.table("endereco").select().eq("id_usuario", user_id).execute()
    if not endereco.data:
        return None
    return Endereco.model_validate(endereco.data[0])

def get_enderecos_repository() -> List[Endereco]:
    return [Endereco.model_validate(endereco) for endereco in client.table("endereco").select().execute().data]

def update_endereco_repository(id: int, data: dict[str, Any]) -> Endereco:
    response = client.table("endereco").update(data).eq("id", id).execute()
    return Endereco.model_validate(response.data[0])

def delete_endereco_repository(id: int) -> None:
    client.table("endereco").delete().eq("id", id).execute()