### config

from database import supabase
from models import Usuario, UsuarioCreate, UsuarioUpdate

client = supabase

### Create user
def create_user(user_data: UsuarioCreate) -> Usuario:
    json_data = user_data.model_dump(mode="json")
    response = client.table("usuarios").insert(json_data).execute()
    return Usuario.model_validate(response.data[0])

### Get user
def get_user_by_id(id: int) -> Usuario:
    return Usuario.model_validate(client.table("usuarios").select().eq("id", id).execute())

### Update user
def update_user(id: int, data: UsuarioUpdate) -> Usuario:
    user: Usuario = get_user_by_id(id)
    if not user:
        raise Exception("Usuário não encontrado")
    json_data = data.model_dump(mode="json", exclude_unset=True)
    response = client.table("usuarios").update(json_data).eq("id", id).execute()

    return Usuario.model_validate(response.data[0])

### delete user
def delete_user(id: int) -> None:
    user: Usuario = get_user_by_id(id)
    if not user:
        raise Exception("Usuário não encontrado")
    client.table("usuarios").delete().eq("id", id).execute()