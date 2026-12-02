from app.agent.agent import executar_avaliacao
from app.errors import ChaveIdempotenciaDuplicada
from app.models.avaliacoes import Avaliacao, AvaliacaoCreate
from app.repositories import avaliacoes as repo


def criar_avaliacao(dados: AvaliacaoCreate, user_id: str | None, idempotency_key: str) -> Avaliacao:
    if user_id:
        existente = repo.obter_por_chave(user_id, idempotency_key)
        if existente:
            return existente

    resultado = executar_avaliacao(
        marca=dados.marca,
        modelo=dados.modelo,
        ano=dados.ano,
        km=dados.km,
        condicao=dados.condicao,
        preco=dados.preco,
    )

    linha = {
        **dados.model_dump(mode="json"),
        "user_id": user_id,
        "idempotency_key": idempotency_key,
        "preco_fipe": resultado.preco_fipe,
        "preco_ajustado": resultado.preco_ajustado,
        "veredito": resultado.veredito,
    }
    try:
        return repo.inserir(linha)
    except ChaveIdempotenciaDuplicada:
        if user_id:
            return repo.obter_por_chave(user_id, idempotency_key)  # type: ignore[return-value]
        raise


def obter_avaliacao(avaliacao_id: str, user_id: str | None) -> Avaliacao | None:
    return repo.obter(avaliacao_id, user_id)


def listar_avaliacoes(user_id: str) -> list[Avaliacao]:
    return repo.listar_por_usuario(user_id)
