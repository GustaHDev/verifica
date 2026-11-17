from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from models.avaliacoes import AvaliacaoCreate, AvaliacaoOutput

from services.avaliacoes import (
    create_avaliacao_service,
    delete_avaliacao_service,
    get_avaliacao_service,
    get_avaliacoes_service,
)


router = APIRouter(
    prefix="/avaliacoes",
    tags=["Avaliações"]
)


@router.post("/", response_model=AvaliacaoOutput, status_code=201)
def create_avaliacao(avaliacao_data: AvaliacaoCreate, user_id: int = Depends(get_current_user)):
    try:
        return create_avaliacao_service(avaliacao_data, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e

@router.get("/{id}", response_model=AvaliacaoOutput, status_code=200)
def get_avaliacao_by_id(id: int, user_id: int = Depends(get_current_user)):
    try:
        return get_avaliacao_service(id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e

@router.get("/", response_model=list[AvaliacaoOutput], status_code=200)
def get_avaliacoes(user_id: int = Depends(get_current_user)):
    try:
        return get_avaliacoes_service(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e

@router.delete("/{id}", status_code=204)
def delete_avaliacao(id: int, user_id: int = Depends(get_current_user)):
    try:
        delete_avaliacao_service(id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e

### ----------------- FEATURE DE FILTRO PARA IMPLEMENTAR NO FUTURO -----------------

# @router.get("/modelo/{modelo}", response_model=ResponseModel, status_code=200)
# def get_avaliacao_by_modelo(modelo: str):
#     try:
#         avaliacoes = get_avaliacoes_by_modelo_service(modelo)
#         return ResponseModel(message=f"{len(avaliacoes)} avaliações encontradas",
#                             data=avaliacoes)
#     except ValueError as e:
#         raise HTTPException(status_code=404, detail=str(e)) from e
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e
    
# @router.get("/min_preco/{min_preco}/max_preco/{max_preco}", response_model=ResponseModel, status_code=200)
# def get_avaliacao_by_preco_range(min_preco: int, max_preco: int):
#     try:
#         avaliacoes = get_avaliacoes_by_preco_range_service(min_preco, max_preco)
#         return ResponseModel(message=f"{len(avaliacoes)} avaliações encontradas",
#                             data=avaliacoes)
#     except ValueError as e:
#         raise HTTPException(status_code=404, detail=str(e)) from e
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}") from e