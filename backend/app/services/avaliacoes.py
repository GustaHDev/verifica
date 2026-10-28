from typing import List

from repositories.avaliacoes import create_avaliacao_repository, delete_avaliacao_repository, get_avaliacao_by_id_repository, get_avaliacoes_by_modelo_repository, get_avaliacoes_by_preco_range_repository, get_avaliacoes_by_user_id_repository, get_avaliacoes_repository, update_avaliacao_repository
from models.avaliacoes import Avaliacao, AvaliacaoCreate, AvaliacaoUpdate


def create_avaliacao_service(avaliacao_data: AvaliacaoCreate) -> Avaliacao:
    json_data = avaliacao_data.model_dump(mode="json")
    return create_avaliacao_repository(json_data)

def get_avaliacao_by_id_service(id: int) -> Avaliacao:
    avaliacao = get_avaliacao_by_id_repository(id)

    if not avaliacao:
        raise Exception("Avaliação não encontrada")
    return avaliacao

def get_avaliacoes_by_user_id_service(user_id: int) -> List[Avaliacao]:
    avaliacoes = get_avaliacoes_by_user_id_repository(user_id)
    if len(avaliacoes) == 0:
        raise ValueError("Nenhuma avaliação encontrada")
    return avaliacoes

def get_avaliacoes_by_modelo_service(modelo: str) -> List[Avaliacao]:
    avaliacoes = get_avaliacoes_by_modelo_repository(modelo)
    if len(avaliacoes) == 0:
        raise ValueError("Nenhuma avaliação encontrada")
    return avaliacoes

def get_avaliacoes_by_preco_range_service(min_preco: int, max_preco: int) -> List[Avaliacao] | str:
    avaliacoes = get_avaliacoes_by_preco_range_repository(min_preco, max_preco)
    if len(avaliacoes) == 0:
        raise ValueError("Nenhuma avaliação encontrada")
    return avaliacoes

def get_avaliacoes_service() -> List[Avaliacao]:
    return get_avaliacoes_repository()

def update_avaliacao_service(id: int, avaliacao_data: AvaliacaoUpdate) -> Avaliacao:
    get_avaliacao_by_id_service(id)
    json_data = avaliacao_data.model_dump(mode="json", exclude_unset=True)
    return update_avaliacao_repository(id, json_data)

def delete_avaliacao_service(id: int) -> None:
    get_avaliacao_by_id_service(id)
    delete_avaliacao_repository(id)