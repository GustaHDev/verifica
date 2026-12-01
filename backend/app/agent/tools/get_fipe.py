import httpx
from langchain_core.tools import tool

_BASE_URL = "https://parallelum.com.br/fipe/api/v2"
_TIMEOUT = 10


def _normalizar(texto: str) -> str:
    return texto.strip().lower()


def _encontrar_marca(itens: list[dict], nome: str) -> dict | None:
    alvo = _normalizar(nome)
    for item in itens:
        if _normalizar(item["name"]) == alvo:
            return item
    for item in itens:
        if alvo in _normalizar(item["name"]) or _normalizar(item["name"]) in alvo:
            return item
    return None


def _encontrar_modelos(itens: list[dict], nome: str) -> list[dict]:
    alvo = _normalizar(nome)
    exatos = [i for i in itens if _normalizar(i["name"]) == alvo]
    if exatos:
        return exatos
    return [i for i in itens if alvo in _normalizar(i["name"])]


def _encontrar_ano(itens: list[dict], ano: int) -> dict | None:
    for item in itens:
        codigo = item["code"].split("-")[0]
        if codigo == str(ano):
            return item
    return None


def _preco_para_float(preco_str: str) -> float:
    limpo = preco_str.replace("R$", "").replace(".", "").replace(",", ".").strip()
    return float(limpo)


@tool
def get_fipe_price(marca: str, modelo: str, ano: int) -> str:
    """Consulta o preço de referência de um veículo na tabela FIPE.

    Args:
        marca: Nome da marca (ex: Volkswagen, Fiat, Honda)
        modelo: Nome do modelo (ex: Gol, Uno, Civic)
        ano: Ano do modelo (ex: 2018, 2020)

    Returns:
        Informações do veículo com preço FIPE, ou mensagem de erro.
    """
    cliente = httpx.Client(timeout=_TIMEOUT, verify=False)

    try:
        marcas = cliente.get(f"{_BASE_URL}/cars/brands").json()
    except httpx.HTTPError:
        return "Erro: não foi possível acessar a API da FIPE."

    marca_encontrada = _encontrar_marca(marcas, marca)
    if not marca_encontrada:
        nomes = ", ".join(m["name"] for m in marcas[:20])
        return f"Marca '{marca}' não encontrada. Algumas marcas disponíveis: {nomes}"

    modelos = cliente.get(
        f"{_BASE_URL}/cars/brands/{marca_encontrada['code']}/models",
    ).json()
    modelos_encontrados = _encontrar_modelos(modelos, modelo)
    if not modelos_encontrados:
        nomes = ", ".join(m["name"] for m in modelos[:20])
        return f"Modelo '{modelo}' não encontrado para {marca_encontrada['name']}. Alguns modelos: {nomes}"

    for modelo_candidato in modelos_encontrados:
        anos = cliente.get(
            f"{_BASE_URL}/cars/brands/{marca_encontrada['code']}/models/{modelo_candidato['code']}/years",
        ).json()
        ano_encontrado = _encontrar_ano(anos, ano)
        if ano_encontrado:
            resultado = cliente.get(
                f"{_BASE_URL}/cars/brands/{marca_encontrada['code']}/models/{modelo_candidato['code']}/years/{ano_encontrado['code']}",
            ).json()
            preco = resultado.get("price", "N/A")
            return (
                f"Veículo: {resultado.get('brand', '')} {resultado.get('model', '')}\n"
                f"Ano: {resultado.get('modelYear', '')}\n"
                f"Combustível: {resultado.get('fuel', '')}\n"
                f"Preço FIPE: {preco}\n"
                f"Valor numérico: {_preco_para_float(preco)}\n"
                f"Mês de referência: {resultado.get('referenceMonth', '')}"
            )

    nomes = ", ".join(m["name"] for m in modelos_encontrados[:10])
    return f"Ano {ano} não encontrado para nenhuma variante de '{modelo}'. Variantes tentadas: {nomes}"
