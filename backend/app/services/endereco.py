from typing import List

from repositories.endereco import (
                                    create_endereco_repository, 
                                    delete_endereco_repository, 
                                    get_endereco_by_user_id_repository, 
                                    update_endereco_repository
                                    )
from models.endereco import Endereco, EnderecoCreate, EnderecoUpdate


def create_endereco_service(endereco_data: EnderecoCreate, user_id: int) -> Endereco:
    json_data = endereco_data.model_dump(mode="json")
    return create_endereco_repository(json_data, user_id)

def get_endereco_by_user_id_service(user_id: int) -> Endereco | None:
    endereco = get_endereco_by_user_id_repository(user_id)
    
    if endereco is None:
        raise ValueError("Não foi possível encontrar o endereço")
    return endereco

def update_endereco_service(user_id: int, endereco_data: EnderecoUpdate) -> Endereco:
    get_endereco_by_user_id_service(user_id)
    json_data = endereco_data.model_dump(mode="json", exclude_unset=True)
    return update_endereco_repository(user_id, json_data)

def delete_endereco_service(user_id: int) -> None:
    get_endereco_by_user_id_service(user_id)
    delete_endereco_repository(user_id)