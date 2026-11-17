from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from models.endereco import EnderecoCreate, EnderecoOutput, EnderecoUpdate
from services.endereco import (
                                create_endereco_service, 
                                get_endereco_by_user_id_service,
                                delete_endereco_service,
                                update_endereco_service
                                )


router = APIRouter(
    prefix="/enderecos",
    tags=["Endereços"]
)


@router.post("/", response_model=EnderecoOutput, status_code=201)
def create_endereco(endereco_data: EnderecoCreate, user_id: int = Depends(get_current_user)):
    try:
        return create_endereco_service(endereco_data, user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e))

@router.get("/usuario/", response_model=EnderecoOutput, status_code=200)
def get_endereco_by_user_id(user_id: int = Depends(get_current_user)):
    try:
        return get_endereco_by_user_id_service(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e

@router.put("/{id}", response_model=EnderecoOutput, status_code=204)
def update_endereco(endereco_data: EnderecoUpdate, user_id: int = Depends(get_current_user)):
    try:
        return update_endereco_service(user_id, endereco_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.delete("/{id}", status_code=204)
def delete_endereco(user_id: int = Depends(get_current_user)):
    try:
        delete_endereco_service(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e