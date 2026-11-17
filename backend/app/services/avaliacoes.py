from typing import List

from repositories.avaliacoes import (
                                    create_avaliacao_repository, 
                                    delete_avaliacao_repository, 
                                    get_avaliacao_repository, 
                                    get_avaliacoes_repository,
                                    # get_avaliacoes_by_modelo_repository, 
                                    # get_avaliacoes_by_preco_range_repository, 
                                    )
from models.avaliacoes import Avaliacao, AvaliacaoCreate


def create_avaliacao_service(avaliacao_data: AvaliacaoCreate, user_id: int) -> Avaliacao:
    json_data = avaliacao_data.model_dump(mode="json")
    return create_avaliacao_repository(json_data, user_id)

def get_avaliacao_service(id: int, user_id: int) -> Avaliacao:
    avaliacao = get_avaliacao_repository(id, user_id)

    if not avaliacao:
        raise Exception("Avaliação não encontrada")
    return avaliacao

def get_avaliacoes_service(user_id: int) -> List[Avaliacao]:
    return get_avaliacoes_repository(user_id)

def delete_avaliacao_service(id: int, user_id: int) -> None:
    get_avaliacao_service(id, user_id)
    delete_avaliacao_repository(id, user_id)

# def get_avaliacoes_by_modelo_service(modelo: str) -> List[Avaliacao]:
#     avaliacoes = get_avaliacoes_by_modelo_repository(modelo)
#     if len(avaliacoes) == 0:
#         raise ValueError("Nenhuma avaliação encontrada")
#     return avaliacoes

# def get_avaliacoes_by_preco_range_service(min_preco: int, max_preco: int) -> List[Avaliacao] | str:
#     avaliacoes = get_avaliacoes_by_preco_range_repository(min_preco, max_preco)
#     if len(avaliacoes) == 0:
#         raise ValueError("Nenhuma avaliação encontrada")
#     return avaliacoes