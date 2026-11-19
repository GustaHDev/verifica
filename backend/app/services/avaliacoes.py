from app.errors import ChaveIdempotenciaDuplicada
from app.models.avaliacoes import Avaliacao, AvaliacaoCreate
from app.repositories import avaliacoes as repo


def criar_avaliacao(dados: AvaliacaoCreate, user_id: str, idempotency_key: str) -> Avaliacao:
    existente = repo.obter_por_chave(user_id, idempotency_key)
    if existente:
        return existente

    # TODO: substituir placeholders pelo resultado real do agente (passo 5)
    linha = {
        **dados.model_dump(mode="json"),
        "user_id": user_id,
        "idempotency_key": idempotency_key,
        "preco_fipe": 0,
        "preco_ajustado": 0,
        "veredito": "pendente",
    }
    try:
        return repo.inserir(linha)
    except ChaveIdempotenciaDuplicada:
        return repo.obter_por_chave(user_id, idempotency_key)  # type: ignore[return-value]


def obter_avaliacao(avaliacao_id: str, user_id: str) -> Avaliacao | None:
    return repo.obter(avaliacao_id, user_id)


def listar_avaliacoes(user_id: str) -> list[Avaliacao]:
    return repo.listar_por_usuario(user_id)
