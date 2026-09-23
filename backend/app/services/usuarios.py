from realtime import List

from repositories.usuarios import create_user_repository, get_user_by_email_repository, get_user_by_id_repository, get_users_repository
from models.usuarios import Usuario, UsuarioCreate


def create_user_service(user_data: UsuarioCreate) -> Usuario:
    json_data = user_data.model_dump(mode="json")
    if get_user_by_email_service(json_data["email"]):
        raise Exception("Esse usuário já existe")
    
    return create_user_repository(json_data)

def get_user_by_id_service(id: int) -> Usuario:
    user = get_user_by_id_repository(id)
    if not user:
        raise Exception("Usuário não encontrado")
    return user

def get_user_by_email_service(email: str) -> Usuario:
    user = get_user_by_email_repository(email)
    if not user:
        raise Exception("Usuário não encontrado")
    return user

def get_users_service() -> List[Usuario]:
    return get_users_repository()