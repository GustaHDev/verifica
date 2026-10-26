from fastapi import APIRouter, HTTPException

from models.endereco import EnderecoCreate, EnderecoUpdate
from models.response_model import ResponseModel
from services.endereco import create_endereco_service, delete_endereco_service, get_endereco_by_id_service, get_endereco_by_user_id_service, get_enderecos_service, update_endereco_service


router = APIRouter(
    prefix="/enderecos",
    tags=["Endereços"]
)


@router.post("/", response_model=ResponseModel, status_code=201)
def create_endereco(endereco_data: EnderecoCreate):
    try:
        endereco = create_endereco_service(endereco_data)
        return ResponseModel(message="Endereço criado com sucesso",
                             data=endereco,)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e))

@router.get("/", response_model=ResponseModel, status_code=200)
def get_enderecos():
    try:
        enderecos = get_enderecos_service()
        return ResponseModel(message="%s endereços encontrados" % len(enderecos),
                             data=enderecos)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.get("/{id}", response_model=ResponseModel, status_code=200)
def get_endereco_by_id(id: int):
    try:
        endereco = get_endereco_by_id_service(id)
        return ResponseModel(message="Endereço encontrado",
                            data=endereco)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e

@router.get("/usuario/{user_id}", response_model=ResponseModel, status_code=200)
def get_endereco_by_user_id(user_id: int):
    try:
        endereco = get_endereco_by_user_id_service(user_id)
        return ResponseModel(message="Endereço encontrado para usuario",
                            data=endereco)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e

@router.put("/{id}", status_code=204)
def update_endereco(id: int, endereco_data: EnderecoUpdate):
    try:
        update_endereco_service(id, endereco_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e


@router.delete("/{id}", status_code=204)
def delete_endereco(id: int):
    try:
        delete_endereco_service(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erro interno do servidor: " + str(e)) from e