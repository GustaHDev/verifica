from fastapi import APIRouter, HTTPException

from models.response_model import ResponseModel
from models.avaliacoes import AvaliacaoCreate, AvaliacaoUpdate

from services.avaliacoes import (
    create_avaliacao_service,
    delete_avaliacao_service,
    get_avaliacao_by_id_service,
    get_avaliacoes_by_modelo_service,
    get_avaliacoes_by_preco_range_service,
    get_avaliacoes_by_user_id_service,
    get_avaliacoes_service,
    update_avaliacao_service,
)


router = APIRouter(
    prefix="/avaliacoes",
    tags=["Avaliações"]
)


@router.post("/", response_model=ResponseModel, status_code=201)
def create_avaliacao(avaliacao_data: AvaliacaoCreate):
    try:
        avaliacao = create_avaliacao_service(avaliacao_data)
        return ResponseModel(message="Avaliação criado com sucesso",
                             data=avaliacao,)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e

@router.get("/{id}", response_model=ResponseModel, status_code=200)
def get_avaliacao_by_id(id: int):
    try:
        avaliacao = get_avaliacao_by_id_service(id)
        return ResponseModel(message="Avaliação encontrada",
                            data=avaliacao)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e

@router.get("/", response_model=ResponseModel, status_code=200)
def get_avaliacoes():
    try:
        avaliacoes = get_avaliacoes_service()
        return ResponseModel(message="%s avaliações encontradas" % len(avaliacoes),
                            data=avaliacoes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e


@router.get("/usuario/{id}", response_model=ResponseModel, status_code=200)
def get_avaliacao_by_user_id(id: int):
    try:
        avaliacoes = get_avaliacoes_by_user_id_service(id)
        return ResponseModel(message=f"{len(avaliacoes)} avaliações encontradas",
                            data=avaliacoes)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e

### TODO
# a forma de buscar não deve ser exata mas aproximada
# modelo 'like' {modelo}, assim evita match case
# (Gol != gol)

@router.get("/modelo/{modelo}", response_model=ResponseModel, status_code=200)
def get_avaliacao_by_modelo(modelo: str):
    try:
        avaliacoes = get_avaliacoes_by_modelo_service(modelo)
        return ResponseModel(message=f"{len(avaliacoes)} avaliações encontradas",
                            data=avaliacoes)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e
    
@router.get("/min_preco/{min_preco}/max_preco/{max_preco}", response_model=ResponseModel, status_code=200)
def get_avaliacao_by_preco_range(min_preco: int, max_preco: int):
    try:
        avaliacoes = get_avaliacoes_by_preco_range_service(min_preco, max_preco)
        return ResponseModel(message=f"{len(avaliacoes)} avaliações encontradas",
                            data=avaliacoes)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e


@router.put("/{id}", status_code=204)
def update_avaliacao(id: int, avaliacao_data: AvaliacaoUpdate):
    try:
        update_avaliacao_service(id, avaliacao_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e


@router.delete("/{id}", status_code=204)
def delete_avaliacao(id: int):
    try:
        delete_avaliacao_service(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e