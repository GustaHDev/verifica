### config

from typing import Any, List

from database import supabase
from models import Usuario

client = supabase

### Create user
def create_user_repository(user_data: dict[str, Any]) -> Usuario:
    response = (
        client
        .table("usuarios")
        .insert(user_data)
        .execute()
    )
    
    return Usuario.model_validate(response.data[0])

### Get user
def get_user_by_id_repository(id: int) -> Usuario | None:
    response = (
        client
        .table("usuarios")
        .select("*")
        .eq("id", id)
        .execute()
    )

    if not response.data:
        return None
    
    return Usuario.model_validate(response.data[0])

def get_user_by_email_repository(email: str) -> Usuario | None:
    response = (
        client
        .table("usuarios")
        .select("*")
        .eq("email", email)
        .execute()
    )

    if not response.data:
        return None
    
    return Usuario.model_validate(response.data[0])

def get_users_repository() -> List[Usuario]:
    response = (
        client
        .table("usuarios")
        .select("*")
        .execute()
    )

    return [
        Usuario.model_validate(user)
        for user in response.data
    ]

### Update user
def update_user_repository(id: int, data: dict[str, Any]) -> Usuario | None:
    response = (client.table("usuarios").update(data).eq("id", id).execute())

    if not response.data:
        return None
    
    return Usuario.model_validate(response.data[0])

### delete user
def delete_user_repository(id: int) -> None:
    (client.table("usuarios").delete().eq("id", id).execute())