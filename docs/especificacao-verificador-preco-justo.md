# Especificação Técnica v2 — Verificador de Preço Justo de Carros Usados

**Projeto de semestre / side project**

**Autor:** Gustavo

**Versão:** 2.0 (novembro de 2026) — substitui a v1

**Finalidade:** servir como base única para (a) revisão de código por um agente de IA e (b) alinhamento do grupo sobre como cada parte do sistema deve ficar.

---

## 0. Como usar este documento

**Para o agente de IA que fará o code review**

1. Trate as regras numeradas `R-xx` (seção 17) como critérios de aprovação/reprovação. Cada uma aponta a seção onde a decisão é explicada.
2. Itens marcados `[PENDENTE]` **não** são violações — são decisões ainda abertas (seção 16). Aponte-os apenas se o código tiver assumido uma resposta sem que ela tenha sido decidida.
3. Se o código divergir deste documento, reporte a divergência citando a regra ou seção. Se o documento for ambíguo, diga que é ambíguo em vez de presumir.
4. A seção 19 lista erros de versões anteriores (v1 e conversas de design). Se o código reproduzir algum deles, é um defeito conhecido.

**Para o grupo**

A seção 18 compara o estado atual do repositório com o estado-alvo e diz o que cada alteração precisa seguir. As seções 6 a 10 trazem os padrões de código que devem ser copiados.

**Níveis de certeza usados**

| Marca | Significado |
|---|---|
| `[DECIDIDO]` | Acordado durante o design do projeto. |
| `[RECOMENDADO]` | Proposta deste documento, derivada das decisões, ainda não confirmada pelo grupo. |
| `[PENDENTE]` | Decisão aberta. |

Cada decisão **técnica** traz referência numerada (seção 20). Decisões puramente de **produto** estão marcadas como tal — a fonte é a decisão do autor, e forçar uma citação externa seria artificial.

---

## 1. Visão geral do produto

O aplicativo avalia se o preço de um carro usado é justo. O usuário preenche **um único formulário**: marca, modelo, ano, quilometragem, condição e, **opcionalmente**, um preço (`preco`).

- Se `preco` foi informado → **avaliação**: o sistema compara `preco` com o preço ajustado e devolve um veredito.
- Se `preco` não foi informado → **sugestão**: o sistema devolve o preço ajustado.

`[DECIDIDO]` Não existe "modo comprador" / "modo vendedor", nem botão ou toggle de modo. A divisão técnica relevante não é *quem é a pessoa*, e sim *se existe um preço para avaliar*. Um vendedor que já tem um preço em mente quer o mesmo comportamento que um comprador avaliando um anúncio; um comprador sem anúncio específico quer o mesmo que um vendedor pedindo sugestão. Sistemas com modos explícitos sofrem de "mode errors": o usuário esquece em que modo está ou seleciona o modo errado, e o sistema responde de forma diferente da intenção real [1]. Derivar o comportamento do dado já fornecido elimina esse estado.

*Decisão de produto (quais situações atendemos) combinada com decisão de UX fundamentada [1] (como o sistema as distingue).*

`[DECIDIDO]` A distinção avaliação/sugestão **não é gravada** em coluna própria: é derivável de `preco IS NULL`. Filtros de histórico ("minhas avaliações" × "minhas sugestões") consultam essa condição diretamente.

`[DECIDIDO]` O nome do campo é `preco` (não `preco_referencia`).

---

## 2. Escopo e fontes de dados

### 2.1 Entrada de dados

`[DECIDIDO]` No MVP, os dados do veículo são digitados pelo usuário no formulário. A entrada fica isolada numa camada de adaptação interna, para permitir no futuro outras formas (link de anúncio com busca sob demanda, leitura de print por IA) sem alterar o núcleo. *Decisão de produto.*

`[DECIDIDO]` Marca, modelo e ano são escolhidos em **seletores em cascata** alimentados pelo catálogo da FIPE. O backend mantém esse catálogo em cache (atualização diária) e **revalida marca/modelo/ano no servidor** a cada avaliação — o frontend não é confiável, pois qualquer cliente HTTP pode enviar valores arbitrários (ver seção 11).

### 2.2 Preço de referência — FIPE

`[DECIDIDO]` A fonte é a API não-oficial da Tabela FIPE mantida em `deividfortuna/fipe`: gratuita, 500 requisições/dia sem token e 1.000/dia com token gratuito; existe plano pago (fipe.api.br) sem limite e com histórico de 1 ano [3]. Esse limite diário é uma **restrição de arquitetura**: cada avaliação consome chamadas, então catálogo e preços precisam de cache (seção 11).

### 2.3 Fontes descartadas

`[DECIDIDO]` OLX e Webmotors **não** são usadas como fonte de dados. Nenhuma das duas oferece API pública para desenvolvedores e os termos de ambas proíbem a coleta automatizada: a OLX veda "realizar web crawling no Site" sem autorização prévia, e a Webmotors veda "raspagem de dados (crawler) [...] por terceiros" [2]. Usá-las como base de um produto comercial seria risco contratual real.

---

## 3. Arquitetura de IA

`[DECIDIDO]` A avaliação **não** é feita por um LLM "decidindo sozinho". A matemática crítica (preço ajustado) vive em código determinístico; o agente orquestra ferramentas (*tools*) e sintetiza o resultado em linguagem natural. Isso evita que o modelo invente preços.

`[DECIDIDO]` **Framework:** LangChain v1, com `create_agent`. O antigo `AgentExecutor` está no pacote `langchain-classic`, em manutenção limitada a correções de segurança até dezembro de 2026, e não deve ser usado em código novo [4].

**Ferramentas do agente `[DECIDIDO]`:**

| Tool | Função | Natureza |
|---|---|---|
| `get_fipe_price` | Consulta a API da FIPE (seção 2.2) e devolve o preço de referência. | Determinística (I/O externo) |
| `calculate_price_adjustment` | Aplica ajuste por quilometragem e condição declarada sobre o preço FIPE. | Determinística, sem IA |
| `TavilySearch` (pacote `langchain-tavily`) | Busca **ao vivo** por problemas crônicos/conhecidos do modelo/ano. | Busca externa |

- Não existe tabela `problemas_conhecidos`. Uma tabela própria exigiria manutenção manual e ficaria desatualizada para veículos recentes; a busca é sempre ao vivo via Tavily [5][6].
- `[RECOMENDADO]` A classificação do veredito (ex.: abaixo / dentro / acima do esperado) deve ser calculada por código a partir de `preco` e `preco_ajustado`; o agente apenas redige a explicação. Isso mantém a regra R-40 (nenhum número de preço sai do LLM).
- `[PENDENTE]` Provedor do LLM, fórmula do ajuste e faixas do veredito (seção 16).

**Reuso:** o mesmo serviço de avaliação (FIPE + ajuste + agente) atende tanto o endpoint autenticado, que persiste, quanto o endpoint anônimo, que não persiste (seção 8).

---

## 4. Autenticação

### 4.1 Provedor e fluxo `[DECIDIDO]`

Supabase Auth, em vez de implementação própria. O **frontend** faz cadastro e login diretamente com o Supabase (`signUp`, `signInWithPassword`, usando a chave publicável) e recebe um JWT de sessão. O **backend não tem rotas de login, cadastro ou logout** — ele apenas valida o JWT recebido em `Authorization: Bearer <token>`.

A senha em texto puro nunca chega ao backend: o Supabase a hasheia com bcrypt e salt único por usuário e guarda só o hash em `auth.users.encrypted_password` [7]. Hashes rápidos como SHA-256 não servem para senha, porque permitem testar bilhões de combinações por segundo se o banco vazar; o padrão atual são algoritmos lentos e adaptativos — Argon2id como primeira escolha, bcrypt como alternativa aceitável [8].

Consequência: **nenhuma tabela ou model da aplicação guarda e-mail ou senha.**

### 4.2 Validação do JWT no backend `[DECIDIDO]`

O Supabase assina os JWTs com chave privada e publica a chave pública no endpoint JWKS `https://<project>.supabase.co/auth/v1/.well-known/jwks.json` [9][14]. O backend valida **localmente** (sem round-trip por requisição) com PyJWT [18]:

| Verificação | Valor |
|---|---|
| Algoritmos aceitos (lista explícita) | `["ES256", "RS256"]` |
| `audience` | `"authenticated"` (valor de `aud` para usuários logados) [15] |
| `issuer` | `f"{SUPABASE_URL}/auth/v1"` [15] |
| Claims obrigados | `exp` e `sub` |
| URL do JWKS | montada a partir da configuração — **nunca** do `jku` do token |
| `user_id` | claim `sub` (UUID do usuário) [15] |

Pré-requisito: o projeto Supabase precisa usar **chaves de assinatura assimétricas**. O endpoint JWKS "não devolve nenhuma chave" se o projeto ainda usa segredo compartilhado (HS256) [14]. Teste uma vez: abra a URL do JWKS e confirme que `keys` não está vazio. Se estiver, migre o projeto para chaves assimétricas (a própria documentação desaconselha verificar tokens HS256 com o segredo no backend [14]).

**Cache das chaves:** use o cache padrão do `PyJWKClient` (conjunto JWKS em cache por 300 s). **Não** habilite `cache_keys=True`: esse cache por chave é LRU "sem expiração por tempo" [29], o que dificultaria a revogação de chaves — risco que a própria documentação do Supabase aponta [14].

### 4.3 Código de referência

```python
# backend/app/auth/jwt.py
import jwt
from jwt import PyJWKClient

from app.config import settings

_ISSUER = f"{settings.supabase_url.rstrip('/')}/auth/v1"
_jwks = PyJWKClient(f"{_ISSUER}/.well-known/jwks.json")  # cache padrão do JWK set


def decodificar_token(token: str) -> dict:
    chave = _jwks.get_signing_key_from_jwt(token)
    return jwt.decode(
        token,
        chave.key,
        algorithms=["ES256", "RS256"],
        audience="authenticated",
        issuer=_ISSUER,
        options={"require": ["exp", "sub"]},
    )
```

```python
# backend/app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError

from app.auth.jwt import decodificar_token

_bearer = HTTPBearer()


def get_current_user(
    cred: HTTPAuthorizationCredentials = Depends(_bearer),
) -> str:
    """Devolve o user_id (claim `sub`) do token. É a ÚNICA fonte de user_id."""
    try:
        payload = decodificar_token(cred.credentials)
    except PyJWTError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload["sub"]
```

---

## 5. Autorização e isolamento de dados

### 5.1 Regra central `[DECIDIDO]`

**O `user_id` usado em qualquer operação vem sempre do token (`get_current_user`), nunca da URL, query string ou corpo da requisição.** Por isso:

- Rotas do próprio usuário ficam sob `/usuarios/me` (não `/usuarios/{id}`).
- Os models de entrada (`AvaliacaoCreate`, `UsuarioUpdate`) **não têm** campo `user_id`.
- Todo método de repository que lê, altera ou apaga dados de usuário recebe `user_id` e o aplica no filtro: `... WHERE id = :id AND user_id = :user_id`.
- Quando o registro não existe **ou pertence a outro usuário**, a resposta é **404** (não 403), para não revelar a existência do recurso.

O risco que isso mitiga é o **BOLA** (*Broken Object Level Authorization*), líder do OWASP API Security Top 10 de 2023: um atacante troca o ID de um objeto na requisição para acessar dados de outro usuário. A mitigação recomendada é verificar, em toda função que usa um ID vindo do cliente, se o usuário logado tem acesso àquele registro; usar IDs aleatórios (UUID) e escrever testes específicos para a autorização [19]. Nota: a mesma fonte alerta que apenas comparar o ID da sessão com o parâmetro da URL *não é suficiente* — por isso a verificação precisa estar **no acesso ao dado** (o filtro do repository), e não só na borda.

### 5.2 RLS não protege o backend `[DECIDIDO]` — correção importante

O backend acessa o Supabase com a **chave secreta** (`SUPABASE_SECRET_KEY`), que **ignora todas as políticas de RLS** (o papel `service_role` tem `BYPASSRLS`) [16]. Logo, **o filtro por `user_id` no repository é a única proteção** nas operações feitas pelo backend. (A v1 deste documento afirmava que RLS impediria o vazamento mesmo com bug no código; isso só vale para acesso com a chave publicável ou com o JWT do usuário.)

`[RECOMENDADO]` Mesmo assim, **habilitar RLS em todas as tabelas** do schema `public`. A chave publicável fica exposta no frontend [16], então qualquer pessoa pode tentar consultar a API REST do Supabase diretamente; com RLS ligado e **sem políticas** para `anon`/`authenticated`, esse acesso direto é negado e só o backend lê/escreve. É a camada de "defesa em profundidade" descrita pela documentação [10]. Se algum dia o frontend passar a ler tabelas diretamente, aí se criam políticas do tipo `auth.uid() = user_id`.

### 5.3 Autorização de planos `[DECIDIDO]`

O usuário **não** altera o próprio `plano`. A mudança de plano é uma função interna `alterar_plano(user_id, plano)` (com `Plano` como `Enum`), não exposta como rota de usuário; no futuro será chamada por um webhook de pagamento, autenticado pela assinatura do provedor de pagamento (não por JWT de usuário).

---

## 6. Arquitetura do backend

### 6.1 Camadas `[DECIDIDO]`

```
router  →  service  →  repository  →  Supabase
```

| Camada | Pode | Não pode |
|---|---|---|
| **router** (`app/routers/`) | Declarar rotas; usar `Depends`, `Header`, `HTTPException`, códigos HTTP; chamar services; traduzir resultado/erro de domínio em resposta HTTP. | Conter regra de negócio ou acessar o banco. |
| **service** (`app/services/`) | Regras de negócio; orquestrar repositories e o agente; receber `user_id` como parâmetro comum. Funções simples `def`. | Importar `fastapi`; usar `Depends`; conhecer HTTP; conter classes. |
| **repository** (`app/repositories/`) | Único ponto de acesso ao Supabase; filtrar por `user_id`; devolver models Pydantic; traduzir erros do banco (ex.: violação de UNIQUE) em erros de domínio. | Conter regra de negócio; conhecer HTTP. |

- `Depends` só existe em routers e em `app/dependencies.py`. Services **não** têm `Depends`.
- Services sinalizam "não encontrado" devolvendo `None` e regras violadas com exceções de domínio; o router converte em 404/409/422.
- **Funções vs. classes:** classes apenas para models Pydantic e `Settings`. Services e repositories são **módulos de funções** importadas individualmente. O client do Supabase é um **singleton de módulo** em `app/database/supabase_client.py`.
- **Imports sempre absolutos** (`from app.services import avaliacoes`), nunca relativos nem misturados, para evitar que o mesmo módulo seja carregado duas vezes com nomes diferentes.
- **Endpoints e services são `def` (síncronos), não `async def`.** O cliente do Supabase é síncrono; a documentação do FastAPI orienta usar `def` quando a biblioteca não suporta `await`, e então a função roda em *threadpool* sem bloquear o servidor [22]. (Se algum dia o código passar a usar um cliente assíncrono, a regra se inverte — decida por módulo, não misture sem critério.)

### 6.2 Estrutura de pastas

`(existe)` = já presente no repositório na última versão conhecida; `(criar)` = a criar. **Confirme contra o repositório atual** antes de revisar.

```
backend/
├── server.py                      (existe) app FastAPI, CORS, include_router
├── pyproject.toml / uv.lock       (existe)
├── .env                           (local, NÃO versionado)
├── .env.example                   (criar) nomes das variáveis, sem valores
├── scripts/
│   └── obter_token.py             (criar) gera JWT de teste (seção 14)
└── app/
    ├── config.py                  (criar) Settings (seção 12)
    ├── dependencies.py            (criar) get_current_user
    ├── auth/jwt.py                (criar) decodificar_token
    ├── errors.py                  (criar) erros de domínio
    ├── models/                    (criar) usuario.py, avaliacao.py
    ├── database/
    │   ├── __init__.py            (existe)
    │   └── supabase_client.py     (existe)
    ├── routers/                   usuarios.py (existe); avaliacoes.py (criar)
    ├── services/                  usuarios.py (existe); avaliacoes.py (criar)
    ├── repositories/              usuarios.py (existe); avaliacoes.py (criar)
    └── agent/                     (criar) tools + create_agent (seção 3)
docs/
└── especificacao-verificador-preco-justo.md   (este arquivo)
frontend/                          (Vite + React, seção 13)
```

### 6.3 Exemplos de referência (avaliações)

```python
# app/repositories/avaliacoes.py
from app.database.supabase_client import supabase
from app.errors import ChaveIdempotenciaDuplicada
from app.models.avaliacao import Avaliacao

_TABELA = "avaliacoes"


def inserir(linha: dict) -> Avaliacao:
    # `linha` já contém user_id (do token) e idempotency_key. Montada no service.
    try:
        dados = supabase.table(_TABELA).insert(linha).execute().data[0]
    except Exception as exc:  # APIError do postgrest — conferir o atributo `code` na versão instalada
        if getattr(exc, "code", None) == "23505":  # unique_violation [26]
            raise ChaveIdempotenciaDuplicada from exc
        raise
    return Avaliacao.model_validate(dados)


def listar_por_usuario(user_id: str) -> list[Avaliacao]:
    linhas = (
        supabase.table(_TABELA).select("*")
        .eq("user_id", user_id)
        .order("criado_em", desc=True)
        .execute().data
    )
    return [Avaliacao.model_validate(l) for l in linhas]


def obter(avaliacao_id: str, user_id: str) -> Avaliacao | None:
    linhas = (
        supabase.table(_TABELA).select("*")
        .eq("id", avaliacao_id)
        .eq("user_id", user_id)      # BOLA: sem este filtro, qualquer id vaza
        .limit(1).execute().data
    )
    return Avaliacao.model_validate(linhas[0]) if linhas else None


def obter_por_chave(user_id: str, idempotency_key: str) -> Avaliacao | None:
    linhas = (
        supabase.table(_TABELA).select("*")
        .eq("user_id", user_id)      # escopo por usuário (seção 10)
        .eq("idempotency_key", idempotency_key)
        .limit(1).execute().data
    )
    return Avaliacao.model_validate(linhas[0]) if linhas else None
```

```python
# app/services/avaliacoes.py  — sem imports de fastapi
from app.errors import ChaveIdempotenciaDuplicada
from app.models.avaliacao import Avaliacao, AvaliacaoCreate
from app.repositories import avaliacoes as repo


def criar_avaliacao(dados: AvaliacaoCreate, user_id: str, idempotency_key: str) -> Avaliacao:
    existente = repo.obter_por_chave(user_id, idempotency_key)
    if existente:                       # reenvio da mesma submissão: não paga LLM/Tavily de novo
        return existente

    resultado = executar_avaliacao(dados)   # revalida catálogo + FIPE + ajuste + agente (seção 3)
    linha = {
        **dados.model_dump(mode="json"),
        "preco_fipe": resultado.preco_fipe,
        "preco_ajustado": resultado.preco_ajustado,
        "veredito": resultado.veredito,
        "user_id": user_id,
        "idempotency_key": idempotency_key,
    }
    try:
        return repo.inserir(linha)
    except ChaveIdempotenciaDuplicada:  # corrida entre duas requisições com a mesma chave
        return repo.obter_por_chave(user_id, idempotency_key)  # type: ignore[return-value]


def obter_avaliacao(avaliacao_id: str, user_id: str) -> Avaliacao | None:
    return repo.obter(avaliacao_id, user_id)
```

```python
# app/routers/avaliacoes.py — único lugar com Depends/Header/HTTPException
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException

from app.dependencies import get_current_user
from app.models.avaliacao import AvaliacaoCreate, AvaliacaoOut
from app.services import avaliacoes as service

router = APIRouter(prefix="/avaliacoes", tags=["avaliacoes"])


@router.post("", status_code=201)
def criar(
    dados: AvaliacaoCreate,
    idempotency_key: UUID = Header(...),          # cabeçalho Idempotency-Key
    user_id: str = Depends(get_current_user),
) -> AvaliacaoOut:
    return service.criar_avaliacao(dados, user_id, str(idempotency_key))


@router.get("/{avaliacao_id}")
def obter(avaliacao_id: UUID, user_id: str = Depends(get_current_user)) -> AvaliacaoOut:
    avaliacao = service.obter_avaliacao(str(avaliacao_id), user_id)
    if avaliacao is None:
        raise HTTPException(404, "Avaliação não encontrada")   # nunca 403
    return avaliacao
```

> O contrato exato service → repository (dict vs. model de inserção) ainda não foi fixado pelo grupo; os exemplos acima são a forma de referência. O que **não** pode mudar: `user_id` vem do token, o filtro por `user_id` está no repository, e o router anota o tipo de saída `AvaliacaoOut`.

---

## 7. Models Pydantic `[DECIDIDO]`

### 7.1 Avaliações

| Model | Campos | Uso |
|---|---|---|
| `AvaliacaoBase` | `marca`, `modelo`, `ano`, `km`, `condicao`, `preco` (opcional) | Campos comuns. |
| `AvaliacaoCreate(AvaliacaoBase)` | — (**sem** `user_id`, **sem** campos calculados) | Corpo do `POST`. |
| `AvaliacaoOut(AvaliacaoBase)` | `id`, `preco_fipe`, `preco_ajustado`, `veredito`, `criado_em` (**sem** `user_id`) | Resposta da API. |
| `Avaliacao(AvaliacaoOut)` | + `user_id` | Linha completa do banco; uso interno (service/repository). |

- Não existe `AvaliacaoUpdate` nem rota `PATCH`/`PUT` de avaliação: avaliações são **imutáveis**. Refazer uma avaliação ("reavaliação") é um **novo `POST`**, porque o preço de referência muda com o tempo e cada avaliação é um retrato daquele momento.
- `condicao` é um enum/valores restritos `[PENDENTE]` (valores exatos a definir).
- **Limites de validação** `[RECOMENDADO]`: `km >= 0`; `ano` entre o mínimo do catálogo e o ano atual; `preco > 0` quando presente; textos com tamanho máximo.

### 7.2 Usuários

| Model | Campos |
|---|---|
| `UsuarioOut` | `id`, `nome`, `plano`, `criado_em` |
| `UsuarioUpdate` | apenas `nome` |
| `Plano` (`Enum`) | `free`, `premium` |

Sem e-mail e sem senha em nenhum model (seção 4.1). `plano` não faz parte de `UsuarioUpdate` (seção 5.3).

### 7.3 Como o `user_id` é removido da resposta

O router **anota o tipo de retorno como `AvaliacaoOut`** (`-> AvaliacaoOut`) mesmo que o service devolva um `Avaliacao`. O FastAPI usa o tipo declarado para "limitar e filtrar" a saída, descartando campos que não estão nele — recurso que a documentação destaca como importante para segurança [21]. Como `Avaliacao` herda de `AvaliacaoOut`, o editor/type-checker aceita o retorno. Preferir **classes separadas** a `response_model_exclude`, porque este último não altera o JSON Schema gerado na documentação da API [21].

### 7.4 Campos extras

Por padrão o Pydantic **ignora** campos não declarados no model (`extra='ignore'`) [23]. Consequência: uma requisição com campo inesperado (ex.: `user_id`, `preco_fipe`, `plano` no corpo) **não quebra** a aplicação e o campo é descartado — ele nunca chega ao service. Não é necessário `extra="forbid"` para segurança; só use se quiser rejeitar explicitamente com 422. (`Settings` usa `extra="ignore"` por outro motivo: o `.env` contém variáveis que a classe não declara.)

---

## 8. Contrato da API

`[DECIDIDO]` = rota definida nas decisões. `[PROVISÓRIO]` = nome sugerido, a confirmar com o grupo.

| Método e caminho | Auth | Entrada | Saída | Observações |
|---|---|---|---|---|
| `GET /usuarios/me` `[DECIDIDO]` | JWT | — | `UsuarioOut` | `user_id` do token. |
| `PATCH /usuarios/me` `[PROVISÓRIO]` (método) | JWT | `UsuarioUpdate` | `UsuarioOut` | Só `nome`. |
| `POST /avaliacoes` `[DECIDIDO]` | JWT | `AvaliacaoCreate` + cabeçalho `Idempotency-Key` (UUID) | `201` `AvaliacaoOut` | Calcula e **persiste**. |
| `GET /avaliacoes` `[DECIDIDO]` | JWT | — | `list[AvaliacaoOut]` | Só do usuário do token. |
| `GET /avaliacoes/{id}` `[DECIDIDO]` | JWT | — | `AvaliacaoOut` ou `404` | Filtra por `id` **e** `user_id`. |
| `POST /avaliar` `[PROVISÓRIO]` | nenhuma | `AvaliacaoCreate` | resultado (mesmos campos de `AvaliacaoOut`, sem `id`/`criado_em`) | **Não persiste** (usuário anônimo). **Prioridade máxima de rate limiting** (seção 11). |
| `GET /catalogo/...` `[PROVISÓRIO]` | nenhuma | marca → modelo → ano | listas | Servido do cache do backend. |
| `DELETE /avaliacoes/{id}` | JWT | — | `204`/`404` | `[PENDENTE]` (seção 16). |
| `PUT /usuarios/me/endereco` | JWT | cidade, estado | — | `[PENDENTE]` — depende da funcionalidade regional. |

**Não existem** rotas de login, cadastro, logout ou troca de senha (seção 4.1). **Não existe** rota para alterar `plano`.

Códigos: `401` token ausente/inválido; `404` recurso inexistente **ou de outro usuário**; `422` validação (Pydantic, catálogo ou cabeçalho `Idempotency-Key` ausente — comportamento padrão do FastAPI para cabeçalho obrigatório); `429` rate limit; `502/503` falha de FIPE/Tavily/LLM (seção 11).

---

## 9. Banco de dados (Supabase / Postgres)

### 9.1 Tabelas `[DECIDIDO]`

**`usuarios`** — `id` (vem do Supabase Auth), `nome` (opcional), `plano` (`free`/`premium`), `criado_em`.

**`enderecos`** — `id`, `user_id` (FK, **único**: um endereço por usuário), `cidade`, `estado`, `criado_em`. Finalidade declarada: no futuro, comparar o preço avaliado com preços praticados na região do usuário. Ter finalidade explícita é o que torna a coleta compatível com o princípio da necessidade da LGPD (Art. 6º, III) [11]. `[RECOMENDADO]` Enquanto a funcionalidade regional não existir, o endereço deve ser **opcional** e não deve ser exigido no cadastro.

**`avaliacoes`** — `id`, `user_id` (FK), `marca`, `modelo`, `ano`, `km`, `condicao`, `preco` (opcional), `preco_fipe`, `preco_ajustado`, `veredito`, `idempotency_key`, `criado_em`. **Sem coluna `modo`** (seção 1).

Não há tabela de problemas conhecidos (seção 3). **Avaliações de usuários anônimos nunca tocam o banco**: ficam no armazenamento local do navegador. Esse desenho segue o princípio da necessidade da LGPD [11].

### 9.2 DDL de referência `[RECOMENDADO]`

Derivado das decisões acima; tipos e `on delete` são proposta. O grupo deve confirmar antes de criar migrações.

```sql
create type public.plano as enum ('free', 'premium');

create table public.usuarios (
  id        uuid primary key references auth.users (id) on delete cascade,
  nome      text,
  plano     public.plano not null default 'free',
  criado_em timestamptz not null default now()
);

create table public.enderecos (
  id        uuid primary key default gen_random_uuid(),
  user_id   uuid not null unique references public.usuarios (id) on delete cascade,
  cidade    text not null,
  estado    text not null,
  criado_em timestamptz not null default now()
);

create table public.avaliacoes (
  id              uuid primary key default gen_random_uuid(),   -- UUID: id não adivinhável [19]
  user_id         uuid not null references public.usuarios (id) on delete cascade,
  marca           text not null,
  modelo          text not null,
  ano             integer not null,
  km              integer not null check (km >= 0),
  condicao        text not null,                                -- valores a definir [PENDENTE]
  preco           numeric(12,2) check (preco > 0),              -- NULL = sugestão
  preco_fipe      numeric(12,2) not null,
  preco_ajustado  numeric(12,2) not null,
  veredito        text not null,
  idempotency_key uuid not null,
  criado_em       timestamptz not null default now(),
  unique (user_id, idempotency_key)                             -- escopo por usuário (seção 10)
);

create index on public.avaliacoes (user_id, criado_em desc);

-- Defesa em profundidade (seção 5.2): RLS ligado, sem políticas para anon/authenticated.
alter table public.usuarios   enable row level security;
alter table public.enderecos  enable row level security;
alter table public.avaliacoes enable row level security;
```

### 9.3 Trigger de criação de usuário `[DECIDIDO]`

Ao criar um usuário em `auth.users`, um *trigger* insere a linha correspondente em `public.usuarios`. É o padrão recomendado pela documentação do Supabase, com `security definer set search_path = ''` [17]; como o `search_path` fica vazio, toda referência precisa ser qualificada pelo schema (`public.usuarios`).

```sql
create function public.handle_new_user()
returns trigger
language plpgsql
security definer set search_path = ''
as $$
begin
  insert into public.usuarios (id, plano) values (new.id, 'free');
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();
```

Atenção: se o trigger falhar, **o cadastro de usuários falha** [17]. Teste criando usuários após qualquer alteração nesta função.

---

## 10. Idempotência na criação de avaliações

**Problema:** impedir duplicatas por duplo clique, retentativa de rede ou reenvio. Há dois tipos de "duplicata" e eles são tratados de forma diferente:

| Tipo | Exemplo | Tratamento |
|---|---|---|
| **Técnica** | O mesmo envio chega duas vezes (duplo clique, retry). | Bloqueada por **chave de idempotência**. |
| **Semântica** | O usuário reavalia o mesmo carro dias depois. | **Permitida** — é uma "reavaliação" (novo `POST`), pois o preço muda com o tempo. |

**Mecanismo `[DECIDIDO]`:**

1. O frontend gera `crypto.randomUUID()` **por tentativa de envio** e o manda no cabeçalho `Idempotency-Key`. Uma retentativa do *mesmo* envio reusa a mesma chave; um novo envio gera outra. O botão de envio é desabilitado ao clicar.
2. A coluna `idempotency_key` tem restrição `UNIQUE (user_id, idempotency_key)`.
3. O service consulta primeiro por `(user_id, idempotency_key)`; se existir, devolve a avaliação existente sem rodar o agente (evita pagar LLM/Tavily duas vezes).
4. Se duas requisições com a mesma chave passarem juntas pela consulta, a segunda falha com violação de unicidade (SQLSTATE `23505` [26]); o repository converte em `ChaveIdempotenciaDuplicada` e o service devolve a linha existente.

**Por que o escopo é `(user_id, idempotency_key)` e não só `idempotency_key` `[DECIDIDO]` — correção:** com a chave sozinha, a consulta `WHERE idempotency_key = ?` poderia devolver a avaliação de **outro usuário** que usasse a mesma chave (UUIDs aleatórios colidem raramente, mas a chave vem do cliente e pode ser forjada de propósito). Isso seria um BOLA [19]. O rascunho do IETF também diz que a unicidade da chave é definida pelo dono do recurso e sugere combinar a chave do cliente com atributos do cliente [25].

O formato é o do rascunho IETF do cabeçalho `Idempotency-Key`: valor `String`, com UUID recomendado [25]. O rascunho ainda prevê `409` para reuso enquanto o original está em processamento e `422` para a mesma chave com **payload diferente** [25]; **`[PENDENTE]`** se o projeto implementará essas respostas no MVP (hoje: devolver a avaliação existente).

---

## 11. Segurança e robustez — backlog

Pergunta que motivou esta seção: *"se alguém chamar um endpoint sem passar pela UI e enviar algo inesperado, isso quebra a aplicação?"* Resposta por item:

| # | Item | Status | Prioridade |
|---|---|---|---|
| 1 | **Rate limiting no endpoint anônimo de avaliação** (e no catálogo) | `[PENDENTE]` implementação | **P0 — antes de qualquer deploy público** |
| 2 | **Revalidar marca/modelo/ano no servidor** contra o catálogo em cache | `[DECIDIDO]`, a implementar | P0 |
| 3 | Limites no Pydantic (`km >= 0`, `ano <= ano atual`, `preco > 0`, tamanhos) | `[RECOMENDADO]` | P0 |
| 4 | Testes de autorização (usuário A não lê/lista/obtém dados do usuário B → `404`) | `[RECOMENDADO]` | P1 |
| 5 | Falha de FIPE/Tavily/LLM: *timeouts*, erro controlado (`502/503`), sem vazar stack trace | `[RECOMENDADO]` | P1 |
| 6 | Cache do catálogo FIPE (atualização diária) e de preços por (marca, modelo, ano) com TTL, por causa da cota de 500/1.000 req/dia [3] | `[DECIDIDO]` (catálogo); TTL `[PENDENTE]` | P1 |
| 7 | CORS restrito a `FRONTEND_ORIGIN` | `[DECIDIDO]` | P1 |
| 8 | Limite de tamanho de corpo/payload | `[RECOMENDADO]` | P2 |
| 9 | Teto de gasto no provedor do LLM e no Tavily | `[RECOMENDADO]` | P1 |

**Por que rate limiting é o item nº 1:** o OWASP API Security Top 10 (API4:2023) descreve APIs sem proteção contra excesso de chamadas, que viram alvo de negação de serviço, e recomenda aplicar limites a **todos** os endpoints, ajustados ao que cada rota realmente precisa [20]. No nosso caso há um agravante que é **inferência deste documento** (a fonte [20] não trata disso): cada avaliação anônima dispara chamadas pagas (LLM e Tavily) e consome a cota diária da FIPE, então um *script* pode gerar custo financeiro, não só indisponibilidade.

**Limitação a conhecer:** a mesma fonte avisa que IPs são fáceis de forjar e recomenda limitar por outras chaves (token, *fingerprint*) quando possível [20]. No endpoint anônimo só há IP disponível; por isso `[RECOMENDADO]` combinar limite por IP **com** um teto global diário para o endpoint (disjuntor) e com o teto de gasto do item 9. Biblioteca/camada para implementar (middleware no FastAPI ou proxy/CDN) `[PENDENTE]`.

**Resposta curta à pergunta:** campos inesperados no corpo são descartados [23]; `user_id` forjado no corpo/URL é ignorado porque o `user_id` vem só do token (seção 5); token forjado é rejeitado pela verificação de assinatura (seção 4.2); acesso a registro alheio devolve `404` (seção 5). Os pontos **ainda abertos** são os itens 1, 2, 3 e 5 acima — enquanto não existirem, a aplicação não deve ser exposta publicamente.

---

## 12. Configuração e variáveis de ambiente

`[DECIDIDO]` Configuração carregada por uma classe `Settings` (`pydantic-settings`) em `app/config.py` — **não** use `os.environ.get` espalhado pelo código. A classe lê variáveis de ambiente e do arquivo `.env` indicado em `model_config`/`SettingsConfigDict` [24]. O caminho do `.env` é **absoluto** (resolvido a partir do arquivo), para funcionar independentemente do diretório em que o servidor é iniciado.

```python
# backend/app/config.py
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"   # backend/.env


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_FILE, extra="ignore")

    supabase_url: str
    supabase_secret_key: str
    supabase_publishable_key: str | None = None   # só para o script de token de dev
    tavily_api_key: str | None = None
    fipe_api_token: str | None = None
    frontend_origin: str = "http://localhost:5173"
    # llm_api_key: [PENDENTE] — depende do provedor escolhido


settings = Settings()  # type: ignore[call-arg]
```

Por que `# type: ignore`: o Pylance reclama de "argumentos ausentes" porque não sabe que os campos são preenchidos pelo ambiente em tempo de execução; é um falso positivo do verificador de tipos. `extra="ignore"` evita erro quando o `.env` tem variáveis que a classe não declara.

| Onde | Variável | Observação |
|---|---|---|
| Backend `.env` | `SUPABASE_URL` | Base da URL do JWKS e do `issuer`. |
| Backend `.env` | `SUPABASE_SECRET_KEY` | **Segredo.** Ignora RLS [16]. Nunca no frontend, nunca no Git. |
| Backend `.env` | `SUPABASE_PUBLISHABLE_KEY` (opcional) | Só para o script de token de desenvolvimento. |
| Backend `.env` | `TAVILY_API_KEY` | Busca de problemas conhecidos. |
| Backend `.env` | `FIPE_API_TOKEN` (opcional) | Sobe a cota para 1.000 req/dia [3]. |
| Backend `.env` | `FRONTEND_ORIGIN` | Origem permitida no CORS. |
| Backend `.env` | chave do LLM | `[PENDENTE]` (provedor não escolhido). |
| Frontend `.env` | `VITE_SUPABASE_URL`, `VITE_SUPABASE_PUBLISHABLE_KEY`, `VITE_API_URL` | Tudo que vai para o frontend é público [16]: **nunca** colocar a chave secreta aqui. |

`.env` fica no `.gitignore`; versionar apenas `.env.example` com os nomes e sem valores.

---

## 13. Frontend

`[DECIDIDO]` Web primeiro; mobile é evolução futura reaproveitando a mesma API. *Decisão de produto.* Stack: **Vite + React** (Next.js foi considerado; escolhido Vite + React por ser mais simples — decisão de produto), com React Router. TanStack Query é sugerido para as chamadas à API `[RECOMENDADO]`.

```
frontend/src/
├── pages/        Home (formulário), Resultado, Historico, Login, Cadastro
├── components/
├── lib/          supabase.ts   (client com chave PUBLICÁVEL)
│                 api.ts        (fetch + header Authorization: Bearer <access_token>)
│                 localHistory.ts (avaliações anônimas em localStorage)
├── hooks/        useAuth.ts
└── types/
```

Comportamento:

- **Cadastro/login** direto com Supabase (`signUp`/`signInWithPassword`); o `access_token` da sessão vai em `Authorization: Bearer` nas chamadas ao backend.
- **Anônimo:** usa o endpoint sem persistência; o resultado é guardado só em `localStorage` (`localHistory.ts`). O acesso ao `localStorage` deve estar em `try/catch` (pode estar bloqueado ou vazio em janela privada).
- **Logado:** usa `POST /avaliacoes` com `Idempotency-Key` gerado por `crypto.randomUUID()` por envio; botão desabilitado após o clique.
- Seletores em cascata (marca → modelo → ano) alimentados pelo catálogo do backend.
- `[PENDENTE]` Fluxo "anônimo → cria conta → salvar o resultado já obtido" (seção 16).

---

## 14. Ambiente de desenvolvimento e testes

**Gerenciador:** `uv`. `uv run` já faz *lock* e *sync* do projeto antes de executar o comando [27], então **não é preciso ativar o venv manualmente** — ativar à mão é o que costuma causar conflito.

```bash
cd backend
uv sync                              # cria/atualiza .venv conforme pyproject.toml e uv.lock
uv run uvicorn server:app --reload   # sobe a API
```

- **Windows:** o erro `Failed to canonicalize script path` indica `.venv` quebrado (tipicamente criado em outro caminho/máquina). Apague `backend/.venv` e rode `uv sync` de novo.
- Rode sempre a partir de `backend/` e use imports absolutos (`app....`).

**Testar rotas autenticadas sem o frontend:**

1. No painel do Supabase, crie **dois usuários de teste** (necessário para testar o isolamento entre usuários, R-03/R-04).
2. Gere um JWT real com o script abaixo (usa a chave **publicável** e senha do usuário — nunca a chave secreta, que não gera token de usuário):

```python
# backend/scripts/obter_token.py
import sys

from supabase import create_client

from app.config import settings


def main(email: str, senha: str) -> None:
    cliente = create_client(settings.supabase_url, settings.supabase_publishable_key)
    sessao = cliente.auth.sign_in_with_password({"email": email, "password": senha})
    print(sessao.session.access_token)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

```bash
uv run python -m scripts.obter_token EMAIL SENHA    # não nomeie o arquivo token.py
```

3. Abra `/docs` (Swagger), clique **Authorize** e cole o token.
4. Teste cruzado: com o token do usuário A, crie uma avaliação; com o token do usuário B, tente `GET /avaliacoes/{id}` dessa avaliação → deve dar `404`.

Os testes automatizados (autorização cruzada, idempotência, validação de limites) estão `[PENDENTE]` de implementação (seção 16).

---

## 15. Modelo de negócio e contexto de mercado

- **Onboarding** `[DECIDIDO]`: avaliação livre, sem cadastro. O cadastro é exigido para **salvar histórico** ou acessar recursos pagos. *Decisão de produto.*
- **Monetização** `[PENDENTE]`: o campo `plano` (`free`/`premium`) já existe em `usuarios`, permitindo plugar cobrança depois sem reestruturar o banco. *Decisão de produto.*
- **Hospedagem de dados:** Supabase, plano gratuito (500 MB de banco, 50 mil usuários ativos/mês no auth, 1 GB de storage, 5 GB de egress; projetos gratuitos pausam após 1 semana de inatividade) [13].
- **Concorrentes** (pesquisa feita durante o design, **não reverificada nesta versão** [28]): o AutoAnalise oferece comparação gratuita FIPE × preço anunciado sem cadastro; o AutoAvalia usa IA com análise de fotos e preços regionais. O **diferencial candidato** do projeto é combinar o veredito de preço com busca **ao vivo** de problemas conhecidos por modelo/ano (seção 3). É uma hipótese ainda não validada com usuários.

---

## 16. Decisões pendentes

| # | Tema | Situação / opções |
|---|---|---|
| 1 | Provedor do LLM | Não escolhido. Define a dependência `langchain-*` e a variável de ambiente. Considerar custo por avaliação (seção 11, itens 1 e 9). |
| 2 | Fórmula de `calculate_price_adjustment` | Não definida. `[RECOMENDADO]` assinatura pura e testável: `(preco_fipe, km, ano, condicao) -> preco_ajustado`, com testes unitários. |
| 3 | Faixas do veredito | Não definidas (ex.: % entre `preco` e `preco_ajustado`). Ver recomendação na seção 3. |
| 4 | Valores de `condicao` | Não definidos (enum ou restrição no banco). |
| 5 | Monetização | Não decidida (seção 15). |
| 6 | `DELETE /avaliacoes/{id}` | Opcional; hoje avaliações só são criadas e lidas. |
| 7 | Fluxo anônimo → cadastro → salvar resultado | Proposta de design oferecida, não decidida (envolve `localHistory` + chave de idempotência). |
| 8 | Comparação regional de preços | Futuro; usaria `enderecos`; só para usuários logados. |
| 9 | Rate limiting (como implementar) | Prioridade máxima (seção 11). |
| 10 | Cache do catálogo/preços FIPE (TTL e armazenamento) | Decidido que existe; detalhes pendentes. |
| 11 | Respostas `409`/`422` de idempotência | Seção 10. |
| 12 | Nomes finais das rotas provisórias | `POST /avaliar`, `/catalogo/...`, endereço (seção 8). |
| 13 | Hospedagem e deploy | Não definido. |
| 14 | Testes automatizados | Não implementados. |

---

## 17. Checklist de code review

Cada item é verificável lendo o código. Reprovar se violado — exceto os marcados **(rec.)**, que decorrem de `[RECOMENDADO]` e devem ser reportados como aviso, não como reprovação.

**Autenticação e autorização**

- **R-01** Nenhuma rota recebe `user_id` por path, query ou corpo; o `user_id` vem só de `Depends(get_current_user)`. (§5.1)
- **R-02** Rotas de dados do próprio usuário usam `/usuarios/me` ou filtram pelo token; não existe `/usuarios/{id}` para dados privados. (§5.1)
- **R-03** Todo método de repository que lê/altera/apaga dados de usuário recebe `user_id` e o aplica no filtro; leitura por id usa `id` **e** `user_id`. (§5.1)
- **R-04** Recurso inexistente **ou de outro usuário** → `404`; nunca `403`; a mensagem não revela existência. (§5.1)
- **R-05** JWT: `algorithms=["ES256","RS256"]` explícito; `audience`, `issuer` e `options={"require":["exp","sub"]}` presentes; JWKS a partir da config (nunca `jku`); sem `verify_signature=False`; sem HS256; sem `python-jose`; sem `cache_keys=True`. (§4.2)
- **R-06** Não há rotas de login/cadastro/logout/senha; nenhuma tabela ou model da aplicação guarda e-mail ou senha. (§4.1)
- **R-07** `SUPABASE_SECRET_KEY` só existe no backend e fora do Git; nada do frontend a referencia. (§5.2, §12)
- **R-08** Não há rota que permita ao usuário alterar o próprio `plano`. (§5.3)

**Camadas e estilo**

- **R-10** `Depends`, `Header`, `HTTPException` e códigos HTTP aparecem **somente** em routers (e `dependencies.py`). (§6.1)
- **R-11** Services não importam `fastapi`, não usam `Depends`, não definem classes e são funções `def`. (§6.1)
- **R-12** Somente repositories acessam o client do Supabase; devolvem models Pydantic; traduzem erros de banco em erros de domínio. (§6.1)
- **R-13** Imports absolutos (`from app...`), sem relativos nem mistura de estilos. (§6.1)
- **R-14** Classes só para models Pydantic e `Settings`; o client do Supabase é singleton de módulo. (§6.1)
- **R-15** Endpoints e services são `def` enquanto o client do Supabase for síncrono. (§6.1)
- **R-16** Configuração lida via `Settings`; nenhum `os.environ.get` disperso. (§12)

**Models**

- **R-20** `AvaliacaoCreate` sem `user_id` e sem campos calculados; `AvaliacaoOut` sem `user_id`; `Avaliacao(AvaliacaoOut)` com `user_id`; rotas anotam `-> AvaliacaoOut`. (§7)
- **R-21** Não existem `AvaliacaoUpdate` nem `PATCH`/`PUT` de avaliação. (§7.1)
- **R-22** `UsuarioUpdate` só tem `nome`; `UsuarioOut` não tem e-mail/senha; `plano` não é editável pelo usuário. (§7.2)
- **R-23 (rec.)** Há limites de validação (`km >= 0`, `ano` plausível, `preco > 0`). (§7.1, §11)
- **R-24** Marca/modelo/ano são revalidados no servidor contra o catálogo. (§2.1, §11)

**Dados**

- **R-30** Não existe coluna/campo `modo`; avaliação × sugestão deriva de `preco IS NULL`. (§1, §9)
- **R-31** `UNIQUE (user_id, idempotency_key)`; a consulta por chave filtra por `user_id` **e** `idempotency_key`; violação de unicidade é tratada devolvendo a linha existente. (§10)
- **R-32** Avaliações anônimas nunca são gravadas no banco. (§9.1)
- **R-33 (rec.)** RLS habilitado em todas as tabelas de `public`. (§5.2, §9.2)
- **R-34** Não há tabela de "problemas conhecidos". (§3)
- **R-35** IDs de recursos são UUID. (§9.2, [19])

**IA**

- **R-40** O preço ajustado é calculado por código determinístico; nenhum número de preço é produzido pelo LLM. (**rec.:** a classificação do veredito também.) (§3)
- **R-41** Usa `create_agent`; não usa `AgentExecutor`. (§3, [4])
- **R-42** O agente tem as tools `get_fipe_price`, `calculate_price_adjustment` e `TavilySearch`. (§3)
- **R-43 (rec.)** Falhas de FIPE/Tavily/LLM têm *timeout* e resposta controlada, sem vazar detalhes internos. (§11)

**Robustez**

- **R-50** O endpoint anônimo e o catálogo têm rate limiting antes de exposição pública. (§11)
- **R-51** CORS restrito a `FRONTEND_ORIGIN`. (§11)

---

## 18. Alterações esperadas: estado atual → alvo

Estado "atual" = última versão conhecida do repositório (`backend/server.py`, `app/routers|services|repositories/usuarios.py`, `app/database/supabase_client.py`, `docs/`). Confirme antes de dividir tarefas.

| # | Alteração | Segue |
|---|---|---|
| 1 | Criar `app/config.py` (`Settings`) e trocar `os.environ.get` por `settings` em `supabase_client.py`. | §12 |
| 2 | Criar `app/auth/jwt.py` e `app/dependencies.py` (`get_current_user`). | §4.2–4.3 |
| 3 | Criar `app/models/` com `Usuario*`, `Plano` e `Avaliacao*` (sem e-mail/senha; sem `user_id` nos models de entrada/saída). | §7 |
| 4 | Refatorar rotas de usuário para `/usuarios/me`, sem `user_id` na URL; `user_id` do token. | §5.1, §8 |
| 5 | Criar router/service/repository de `avaliacoes` com filtro por `user_id`, `404` em recurso alheio e `Idempotency-Key`. | §6.3, §10 |
| 6 | Criar `errors.py` com `ChaveIdempotenciaDuplicada` e demais erros de domínio. | §6.1 |
| 7 | Criar migrações SQL: tabelas, `UNIQUE (user_id, idempotency_key)`, trigger `handle_new_user`, RLS ligado. | §9 |
| 8 | Configurar CORS por `FRONTEND_ORIGIN` em `server.py`. | §11 |
| 9 | Implementar catálogo em cache + revalidação servidor. | §2.1, §11 |
| 10 | Implementar rate limiting no endpoint anônimo e no catálogo. | §11 |
| 11 | Criar `app/agent/` (tools + `create_agent`) e o serviço de avaliação; endpoint anônimo sem persistência. | §3 |
| 12 | Criar `scripts/obter_token.py` e `.env.example`; manter `.env` no `.gitignore`. | §12, §14 |
| 13 | Frontend: `lib/supabase.ts`, `lib/api.ts` (Bearer), `lib/localHistory.ts`, `hooks/useAuth.ts`, geração de `Idempotency-Key`. | §13 |
| 14 | Testes: isolamento entre usuários, idempotência, limites de validação. | §11, §14 |

---

## 19. Registro de correções (erros de versões anteriores)

Quem tiver lido a v1 ou as conversas de design deve considerar estas correções. Se o código reproduzir algum item, é defeito conhecido.

| # | Antes | Agora | Motivo |
|---|---|---|---|
| 1 | "RLS impede vazamento mesmo se o código esquecer de filtrar por `user_id`". | O backend usa a chave secreta, que ignora RLS; **o filtro no repository é a proteção primária**. RLS fica como defesa contra acesso direto com a chave publicável. | [16] |
| 2 | Uso de `python-jose` para validar JWT. | **PyJWT** (`PyJWKClient` + `jwt.decode`). | [18] |
| 3 | Algoritmo aceito: só `ES256`. | `["ES256", "RS256"]`. | Chaves de assinatura do Supabase podem ser de curva elíptica ou RSA [14]. |
| 4 | `PyJWKClient(..., cache_keys=True)`. | Cache padrão do JWK set (300 s); sem `cache_keys`. | `cache_keys` não expira por tempo [29]; atrapalha a revogação [14]. |
| 5 | Services e endpoints `async def`. | `def` síncrono. | Client do Supabase é síncrono [22]. |
| 6 | Existência de `AvaliacaoUpdate` / `PATCH` de avaliação. | Removidos; reavaliar = novo `POST`. | Avaliação é retrato imutável (§7.1). |
| 7 | Consulta de idempotência por `idempotency_key` apenas. | Por `(user_id, idempotency_key)`, com `UNIQUE` composto. | Evita vazar avaliação de outro usuário (BOLA) [19][25]. |
| 8 | Mistura de imports relativos e absolutos. | Somente absolutos (`app....`). | Evita carregar o mesmo módulo duas vezes. |
| 9 | Campo `preco_referencia` e coluna `modo`. | `preco`; sem `modo`. | §1. |
| 10 | Variáveis lidas com `os.environ.get`. | `Settings` (`pydantic-settings`). | O `.env` não era carregado dessa forma (§12). |
| 11 | Referência de scraping vinda de ferramenta que faz scraping; link do `AgentExecutor` sem a informação de depreciação. | Termos oficiais de OLX/Webmotors [2]; página `langchain-classic` [4]. | Fontes inadequadas na v1. |

---

## 20. Referências

1. Raskin, Jef. *The Humane Interface: New Directions for Designing Interactive Systems*. Addison-Wesley, 2000 (síntese: Raskin Center — https://raskincenter.org/jef/humane-interface/).
2. Grupo OLX — *Termos e Condições Gerais de Uso* (27/02/2025), seção 9.2 (veda "realizar web crawling no Site" sem autorização prévia). https://ajuda.olx.com.br/public/Termos_e_Condicoes_de_Uso_OLX_27022025_727855f932.pdf — e Webmotors — *Termos de Uso e Política de Privacidade*, seção 6 (veda "raspagem de dados (crawler) [...] por terceiros"). https://www.webmotors.com.br/seguranca/politica-de-privacidade/
3. GitHub — `deividfortuna/fipe`, biblioteca e API da Tabela FIPE. https://github.com/deividfortuna/fipe
4. LangChain Reference — *Agents* (pacote `langchain-classic`, onde vive o `AgentExecutor`; manutenção limitada a correções de segurança até dezembro de 2026). https://reference.langchain.com/python/langchain-classic/agents
5. LangChain Docs — *Tavily search integration*. https://docs.langchain.com/oss/python/integrations/tools/tavily_search
6. Tavily Docs — *About*. https://docs.tavily.com/documentation/about
7. Supabase Docs — *Password security* (bcrypt e salt). https://supabase.com/docs/guides/auth/password-security
8. OWASP Cheat Sheet Series — *Password Storage Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
9. Supabase — *JWT Signing Keys*. https://supabase.com/features/jwt-signing-keys
10. Supabase Docs — *Row Level Security*. https://supabase.com/docs/guides/database/postgres/row-level-security
11. Presidência da República — Lei nº 13.709/2018 (LGPD), Art. 6º. https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
12. FastAPI — Documentação oficial. https://fastapi.tiangolo.com/
13. Supabase Docs — *About billing on Supabase* (limites do plano gratuito). https://supabase.com/docs/guides/platform/billing-on-supabase
14. Supabase Docs — *JSON Web Token (JWT)* (verificação via JWKS; endpoint não devolve chaves sem assinatura assimétrica; recomendação contra verificar HS256 com o segredo; cuidado com cache de chaves). https://supabase.com/docs/guides/auth/jwts
15. Supabase Docs — *JWT Claims Reference* (`aud` = `"authenticated"`, `iss`, `sub`, `exp`). https://supabase.com/docs/guides/auth/jwt-fields
16. Supabase Docs — *Understanding API keys* (chave secreta ignora RLS — `service_role` tem `BYPASSRLS`; chave publicável é segura para expor e só alcança o que o RLS permite). https://supabase.com/docs/guides/api/api-keys
17. Supabase Docs — *User Management* (padrão do *trigger* `handle_new_user`; aviso de que falha no trigger bloqueia cadastros). https://supabase.com/docs/guides/auth/managing-user-data
18. PyJWT — *Usage Examples* (`PyJWKClient`, verificação de `audience`/`issuer`, `options={"require": [...]}`). https://pyjwt.readthedocs.io/en/stable/usage.html
19. OWASP — *API Security Top 10 2023, API1: Broken Object Level Authorization*. https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/
20. OWASP API Security Top 10 2023, *API4: Unrestricted Resource Consumption* (via apisecurity.io). https://apisecurity.io/owasp-api-security-top-10/api4-2023-unlimited-resource-consumption/
21. FastAPI — *Response Model* (a saída é limitada/filtrada ao tipo declarado; `UserIn`/`UserOut`; herança). https://fastapi.tiangolo.com/tutorial/response-model/
22. FastAPI — *Concurrency and async / await* (usar `def` quando a biblioteca não suporta `await`; `def` roda em threadpool). https://fastapi.tiangolo.com/async/
23. Pydantic — *Configuration* (`extra` padrão é `'ignore'`). https://pydantic.dev/docs/validation/2.12/api/pydantic/config/
24. Pydantic — *pydantic-settings* (`BaseSettings`, `env_file`). https://pydantic.dev/docs/validation/2.12/api/pydantic_settings/
25. IETF HTTPAPI WG — *The Idempotency-Key HTTP Header Field* (Internet-Draft; UUID recomendado; `409`/`422`; chave composta). https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header
26. PostgreSQL — *Appendix A. PostgreSQL Error Codes* (`23505` = `unique_violation`). https://postgresql.org/docs/18/errcodes-appendix.html
27. uv (Astral) — *Locking and syncing* (`uv run` faz lock e sync antes de executar). https://docs.astral.sh/uv/concepts/projects/sync/
28. Concorrentes consultados durante o design (conteúdo **não reverificado** nesta versão): AutoAnalise — https://autoanalise.com/autoanalise-consulta-preco-fipe-2026/ ; AutoAvalia — https://autoavalia.ia.br/
29. PyJWT — *API Reference* (`PyJWKClient`: `cache_keys=False` por padrão, cache LRU "sem expiração por tempo"; `cache_jwk_set=True`, `lifespan=300`). https://pyjwt.readthedocs.io/en/latest/api.html
