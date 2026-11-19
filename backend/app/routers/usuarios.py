from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.models.usuarios import UsuarioOut, UsuarioUpdate
from app.services import usuarios as service

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.get("/me")
def obter_perfil(user_id: str = Depends(get_current_user)) -> UsuarioOut:
    usuario = service.obter_usuario(user_id)
    if usuario is None:
        raise HTTPException(404, "Usuário não encontrado")
    return usuario


@router.patch("/me")
def atualizar_perfil(
    dados: UsuarioUpdate,
    user_id: str = Depends(get_current_user),
) -> UsuarioOut:
    usuario = service.atualizar_usuario(user_id, dados)
    if usuario is None:
        raise HTTPException(404, "Usuário não encontrado")
    return usuario
