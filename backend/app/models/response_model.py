from typing import Any

from pydantic import BaseModel


class ResponseModel(BaseModel):
    message: str
    data: Any | None = None