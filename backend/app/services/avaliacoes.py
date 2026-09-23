from typing import List

from repositories.avaliacoes import create_avaliacao_repository, delete_avaliacao_repository, get_avaliacao_by_id_repository, get_avaliacoes_by_modelo_repository, get_avaliacoes_by_preco_range_repository, get_avaliacoes_by_user_id_repository, update_avaliacao_repository
from models.avaliacoes import Avaliacao, AvaliacaoCreate, AvaliacaoUpdate


async def create_avaliacao_service(avaliacao_data: AvaliacaoCreate) -> Avaliacao:
    json_data = avaliacao_data.model_dump(mode="json")
    return await create_avaliacao_repository(json_data)

async def get_avaliacao_by_id_service(id: int) -> Avaliacao:
    avaliacao = await get_avaliacao_by_id_repository(id)

    if not avaliacao:
        raise Exception("Avaliação não encontrada")
    return avaliacao

async def get_avaliacoes_by_user_id_service(user_id: int) -> List[Avaliacao]:
    return await get_avaliacoes_by_user_id_repository(user_id)

async def get_avaliacoes_by_modelo_service(modelo: str) -> List[Avaliacao]:
    return await get_avaliacoes_by_modelo_repository(modelo)

async def get_avaliacoes_by_preco_range_service(min_preco: int, max_preco: int) -> List[Avaliacao]:
    return await get_avaliacoes_by_preco_range_repository(min_preco, max_preco)

async def update_avaliacao_service(id: int, avaliacao_data: AvaliacaoUpdate) -> Avaliacao:
    avaliacao: Avaliacao = await get_avaliacao_by_id_service(id)
    json_data = avaliacao_data.model_dump(mode="json", exclude_unset=True)
    return await update_avaliacao_repository(id, json_data)

async def delete_avaliacao_service(id: int) -> None:
    avaliacao: Avaliacao = await get_avaliacao_by_id_service(id)
    await delete_avaliacao_repository(id)