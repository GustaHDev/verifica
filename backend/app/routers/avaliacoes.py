from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException

from app.dependencies import get_current_user, get_optional_user
from app.models.avaliacoes import AvaliacaoCreate, AvaliacaoOut
from app.services import avaliacoes as service

router = APIRouter(prefix="/avaliacoes", tags=["avaliacoes"])


@router.post("", status_code=201)
def criar(
    dados: AvaliacaoCreate,
    idempotency_key: UUID = Header(...),
    user_id: str | None = Depends(get_optional_user),
) -> AvaliacaoOut:
    return service.criar_avaliacao(dados, user_id, str(idempotency_key))


@router.get("/{avaliacao_id}")
def obter(
    avaliacao_id: UUID,
    user_id: str | None = Depends(get_optional_user),
) -> AvaliacaoOut:
    avaliacao = service.obter_avaliacao(str(avaliacao_id), user_id)
    if avaliacao is None:
        raise HTTPException(404, "Avaliação não encontrada")
    return avaliacao


@router.get("")
def listar(user_id: str = Depends(get_current_user)) -> list[AvaliacaoOut]:
    return service.listar_avaliacoes(user_id)
