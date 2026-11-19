from app.models.usuarios import UsuarioOut, UsuarioUpdate
from app.repositories import usuarios as repo


def obter_usuario(user_id: str) -> UsuarioOut | None:
    return repo.obter(user_id)


def atualizar_usuario(user_id: str, dados: UsuarioUpdate) -> UsuarioOut | None:
    return repo.atualizar(user_id, dados.model_dump(exclude_unset=True))
