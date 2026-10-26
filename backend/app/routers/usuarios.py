from fastapi import APIRouter, HTTPException

from models.response_model import ResponseModel
from models.usuarios import UsuarioCreate, UsuarioUpdate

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


@router.post("/", response_model=ResponseModel, status_code=201)
def create_user(user_data: UsuarioCreate):
    try:
        user = create_user_service(user_data)
        return ResponseModel(message="Usuário criado com sucesso",
                             data=user,)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.get("/", response_model=ResponseModel, status_code=200)
def get_users():
    try:
        users = get_users_service()
        return ResponseModel(message="%s usuários encontrados" % len(users),
                            data=users)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.get("/email/{email}", response_model=ResponseModel, status_code=200)
def get_user_by_email(email: str):
    try:
        user = get_user_by_email_service(email)
        return ResponseModel(message="Usuário encontrado",
                            data=user)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.get("/{id}", response_model=ResponseModel, status_code=200)
def get_user_by_id(id: int):
    try:
        user = get_user_by_id_service(id)
        return ResponseModel(message="Usuário encontrado",
                            data=user)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor") from e


@router.put("/{id}", status_code=204)
def update_user(id: int, user_data: UsuarioUpdate):
    try:
        update_user_service(id, user_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.delete("/{id}", status_code=204)
def delete_user(id: int):
    try:
        delete_user_service(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e