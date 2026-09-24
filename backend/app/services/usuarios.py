from realtime import List

from repositories.usuarios import ( 
    create_user_repository,
    delete_user_repository,
    get_user_by_email_repository, 
    get_user_by_id_repository, 
    get_users_repository,
    update_user_repository,
)
from models.usuarios import Usuario, UsuarioCreate, UsuarioUpdate


def create_user_service(user_data: UsuarioCreate) -> Usuario:
    existing_user = get_user_by_email_repository(user_data.email)

    if existing_user:
        raise ValueError("E-mail já cadastrado")
    
    return create_user_repository(
        user_data.model_dump()
    )

def get_user_by_id_service(id: int) -> Usuario:
    user = get_user_by_id_repository(id)

    if user is None:
        raise ValueError("Usuário não encontrado")
    
    return user

def get_user_by_email_service(email: str) -> Usuario:
    user = get_user_by_email_repository(email)

    if user is None:
        raise ValueError("Usuário não encontrado")
    
    return user

def get_users_service() -> list[Usuario]:
    return get_users_repository()

def update_user_service(
    id: int,
    user_data: UsuarioUpdate
) -> Usuario:

    user = get_user_by_email_repository(id)

    if user is None:
        raise ValueError("Usuário não encontrado")

    data = user_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if "email" in data:
        existing_user = get_user_by_email_repository(data["email"])

        if existing_user and existing_user.id != id:
            raise ValueError("E-mail já cadastrado")

    updated_user = update_user_repository(id, data)

    if updated_user is None:
        raise ValueError("Usuário não encontrado")

    return updated_user

def delete_user_service(id: int) -> None:
    user = get_user_by_id_repository(id)

    if user is None:
        raise ValueError("Usuário não encontrado")

    delete_user_repository(id)