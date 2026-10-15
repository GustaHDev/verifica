import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "app"))

from fastapi import FastAPI
from routers.usuarios import router as usuarios_router

app = FastAPI()

app.include_router(usuarios_router)


@app.get("/")
def read_root():
    return {"message": "Hello World"}