from fastapi import APIRouter

from models.usuarios import Usuario, UsuarioCreate, UsuarioUpdate

from services.usuarios import (
    create_user_service,
    delete_user_service,
    get_user_by_email_service,
    get_user_by_id_service,
    get_users_service,
    update_user_service,
)


router = APIRouter(
    prefix="/usuarios",
    tags=["Usuários"]
)


@router.post("/", response_model=Usuario)
def create_user(user_data: UsuarioCreate):
    return create_user_service(user_data)


@router.get("/", response_model=list[Usuario])
def get_users():
    return get_users_service()


@router.get("/email/{email}", response_model=Usuario)
def get_user_by_email(email: str):
    return get_user_by_email_service(email)


@router.get("/{id}", response_model=Usuario)
def get_user_by_id(id: int):
    return get_user_by_id_service(id)


@router.put("/{id}", response_model=Usuario)
def update_user(id: int, user_data: UsuarioUpdate):
    return update_user_service(id, user_data)


@router.delete("/{id}")
def delete_user(id: int):
    delete_user_service(id)

    return {"message": "Usuário deletado com sucesso"}