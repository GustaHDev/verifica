import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "app"))

from fastapi import FastAPI
from app.routers.usuarios import router as usuarios_router
from app.routers.endereco import router as enderecos_router
from app.routers.avaliacoes import router as avaliacoes_router


app = FastAPI()

app.include_router(usuarios_router)
app.include_router(enderecos_router)
app.include_router(avaliacoes_router)

@app.get("/")
def read_root():
    return {"message": "Hello World"}