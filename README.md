# Verifica

Ferramenta para análise e sugestão de preços de veículos usados no Brasil. Consulta a tabela FIPE, pesquisa custos de reparo e itens adicionais, e gera um veredito com auxílio de IA.

## Arquitetura

```
frontend/          React + TypeScript (Vite)
backend/           FastAPI + LangGraph (agente IA)
  app/
    agent/         Agente avaliador (Gemini + Tavily + FIPE)
    routers/       Endpoints REST
    services/      Lógica de negócio
    repositories/  Acesso ao Supabase
    auth/          Autenticação JWT
```

**Banco de dados e autenticação:** Supabase (PostgreSQL + Auth)

## Como funciona

1. O usuário informa marca, modelo, ano, quilometragem, condição e (opcionalmente) o preço pedido.
2. O agente IA consulta a tabela FIPE para obter o preço de referência.
3. Pesquisa via Tavily os custos de reparos necessários e valor de itens recém-trocados.
4. Calcula o preço ajustado e emite um veredito: se o preço está justo, abaixo ou acima do valor de mercado.

## Pré-requisitos

- Python 3.14+
- Node.js 18+
- Conta no [Supabase](https://supabase.com)
- Chave de API do [Google AI Studio](https://aistudio.google.com) (Gemini)
- Chave de API do [Tavily](https://tavily.com)

## Configuração

### Backend

Crie `backend/.env`:

```env
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_SECRET_KEY=sua-service-role-key
SUPABASE_PUBLISHABLE_KEY=sua-anon-key
GOOGLE_API_KEY=sua-chave-gemini
TAVILY_API_KEY=sua-chave-tavily
FRONTEND_ORIGIN=http://localhost:5173
```

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate   # Windows
pip install -e .
fastapi dev server.py
```

### Frontend

Crie `frontend/.env`:

```env
VITE_SUPABASE_URL=https://seu-projeto.supabase.co
VITE_SUPABASE_ANON_KEY=sua-anon-key
VITE_API_URL=http://localhost:8000
```

```bash
cd frontend
npm install
npm run dev
```

## API

| Metodo | Rota                    | Descricao                        | Auth       |
|--------|-------------------------|----------------------------------|------------|
| POST   | `/avaliacoes`           | Cria uma avaliacao de veiculo    | Opcional   |
| GET    | `/avaliacoes`           | Lista avaliacoes do usuario      | Obrigatorio|
| GET    | `/avaliacoes/{id}`      | Consulta uma avaliacao           | Opcional   |
| GET    | `/usuarios/me`          | Perfil do usuario logado         | Obrigatorio|
| PATCH  | `/usuarios/me`          | Atualiza perfil                  | Obrigatorio|

## Stack

- **Frontend:** React 19, React Router, TanStack Query, Supabase Auth
- **Backend:** FastAPI, LangGraph, LangChain, Pydantic
- **IA:** Google Gemini 3.6 Flash
- **Ferramentas do agente:** API FIPE (Parallelum), Tavily Search
- **Banco:** Supabase (PostgreSQL)
