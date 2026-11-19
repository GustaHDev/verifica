from app.models.avaliacoes import Avaliacao, AvaliacaoCreate
from app.repositories import avaliacoes as repo


def criar_avaliacao(dados: AvaliacaoCreate, user_id: str, idempotency_key: str) -> Avaliacao:
    # TODO: integrar agente (FIPE + ajuste + Tavily) — por enquanto salva com placeholders
    linha = {
        **dados.model_dump(mode="json"),
        "user_id": user_id,
        "idempotency_key": idempotency_key,
        "preco_fipe": 0,
        "preco_ajustado": 0,
        "veredito": "pendente",
    }
    return repo.inserir(linha)


def obter_avaliacao(avaliacao_id: str, user_id: str) -> Avaliacao | None:
    return repo.obter(avaliacao_id, user_id)


def listar_avaliacoes(user_id: str) -> list[Avaliacao]:
    return repo.listar_por_usuario(user_id)
