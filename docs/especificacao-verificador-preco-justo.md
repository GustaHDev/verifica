# Especificação Técnica — Verificador de Preço Justo de Carros Usados

**Projeto de semestre / side project**
**Autor:** Gustavo

---

## Sobre este documento

Este documento consolida as decisões de produto e arquitetura definidas para o projeto. Cada decisão **técnica** (que dependeu de uma ferramenta, framework, norma ou fato externo) traz uma referência específica, numerada e listada na seção 9. Decisões puramente de **produto** (escolhas de negócio sem uma "resposta certa" externa a se citar) estão marcadas como tal — nesses casos, a fonte é a própria decisão do autor do projeto, e forçar uma citação externa seria artificial.

---

## 1. Visão geral

O aplicativo avalia se o preço de um carro usado é justo. Duas situações motivaram o produto — alguém com um preço específico em mãos querendo saber se vale a pena, e alguém sem preço definido querendo uma sugestão — mas a divisão técnica correta entre elas não é "quem é a pessoa" (comprador ou vendedor). É simplesmente se existe ou não um **preço de referência** para avaliar:

- Se o usuário informa um preço de referência — de um anúncio que encontrou, ou um valor que ele mesmo tem em mente para cobrar — o sistema compara esse valor com o preço ajustado e devolve um veredito
- Se nenhum preço é informado, o sistema devolve o preço ajustado como sugestão

Um vendedor que já tem um preço em mente quer o mesmo comportamento que um comprador avaliando um anúncio; um comprador ainda sem anúncio específico quer o mesmo comportamento que um vendedor pedindo sugestão. Rotular isso como "modo comprador/vendedor" carregaria uma suposição sobre quem é a pessoa que a lógica do sistema não usa em nenhum momento.

O campo de preço é opcional num formulário único; a intenção do usuário é inferida do preenchimento desse campo, não selecionada por um botão ou toggle de modo. Essa escolha evita uma classe conhecida de erro de interface: sistemas com modos explícitos sofrem de "mode errors" — o usuário esquece em que modo está, ou seleciona o modo errado, e o sistema responde de um jeito que não corresponde à intenção real dele, mesmo que a ação do usuário tenha sido exatamente a pretendida [1]. Ao derivar o comportamento diretamente do dado já fornecido, não existe um estado de modo separado para esquecer ou selecionar errado.

*Combina uma decisão de produto (quais situações o produto atende) com uma decisão de UX fundamentada [1] (como o sistema distingue entre elas).*

---

## 2. Entrada de dados

Na primeira versão (MVP), os dados do veículo (marca, modelo, ano, km, condição e, opcionalmente, um preço de referência) são inseridos manualmente pelo usuário via formulário. A entrada é isolada numa camada de adaptação interna, permitindo trocar o método de entrada no futuro — link do anúncio (busca sob demanda) ou leitura de print via IA — sem alterar o núcleo do sistema.

*Decisão de produto — sem referência externa.*

Duas fontes de dados de mercado foram avaliadas e descartadas como pilar do MVP: OLX e Webmotors não oferecem API pública para desenvolvedores, e os Termos de Uso de ambas as plataformas proíbem expressamente a coleta automatizada — a OLX veda "realizar web crawling no site" sem autorização prévia dos titulares, e a Webmotors veda "raspagem de dados (crawler) [...] por terceiros" [2] — o que representa risco contratual real caso usado como base de um produto comercial.

---

## 3. Preço de referência — API da FIPE

A fonte de preço de referência é a API não-oficial da Tabela FIPE mantida no repositório `deividfortuna/fipe`, ativa desde 2015. É gratuita, com limite de 500 requisições/dia sem token de acesso, ou 1.000/dia com token gratuito; um plano pago (fipe.api.br) remove o limite e adiciona histórico de 1 ano de preços [3]. Para o volume esperado do MVP, o limite gratuito é suficiente.

---

## 4. Arquitetura de IA — agente com ferramentas (LangChain)

A avaliação não é feita por um LLM "decidindo sozinho" — a matemática crítica (cálculo de preço ajustado) vive em código determinístico, e o papel do agente é orquestrar chamadas de ferramentas (*tools*) e sintetizar o resultado em linguagem natural. Essa separação evita que o modelo "alucine" preços.

**Framework:** LangChain, usando `create_agent` — o padrão atual (LangChain v1) para construir agentes com ferramentas. O antigo `AgentExecutor` está em modo de manutenção, com fim de suporte previsto para dezembro de 2026, e não é mais recomendado para projetos novos [4].

**Ferramentas do agente:**

1. **`get_fipe_price`** — consulta a API da FIPE (seção 3) e retorna o preço de referência
2. **`calculate_price_adjustment`** — função determinística (sem IA) que aplica ajustes por quilometragem e condição declarada sobre o preço FIPE
3. **Busca de problemas conhecidos, via Tavily** — em vez de uma tabela própria (que exigiria manutenção manual constante e ficaria desatualizada para veículos recém-lançados), o agente usa a ferramenta `TavilySearch`, com integração oficial e pronta para LangChain através do pacote `langchain-tavily` [5]. O Tavily é um motor de busca desenhado especificamente para agentes de IA, otimizado para retornar resultados factuais e atuais [6].

---

## 5. Autenticação e segurança

**Provedor:** Supabase Auth, em vez de implementação própria. A senha em texto puro nunca chega ao backend da aplicação — ela é hasheada com bcrypt e um salt aleatório único por usuário, diretamente nos servidores do Supabase, e apenas o hash é armazenado (coluna `encrypted_password` da tabela `auth.users`) [7].

Essa escolha segue a recomendação vigente para armazenamento de senhas: hashes rápidos de propósito geral, como SHA-256, não são adequados para senha, porque permitem que um invasor teste bilhões de combinações por segundo em hardware moderno caso o banco vaze. O padrão atual são algoritmos lentos e adaptativos — Argon2id como primeira escolha, bcrypt como alternativa aceitável — que tornam esse tipo de ataque inviável [8].

**Validação do token no backend:** o Supabase assina os JWTs de sessão com uma chave privada própria e expõe a chave pública correspondente por um endpoint JWKS (`/auth/v1/.well-known/jwks.json`). Isso permite validação assimétrica local, no próprio backend em FastAPI, sem round-trip de rede a cada requisição — o backend verifica a assinatura do token com a chave pública, confere expiração/emissor/audiência, e extrai o `user_id` do claim `sub` [9].

**Camada extra — Row Level Security (RLS):** políticas de RLS no Postgres funcionam como uma segunda trava, no nível do banco, que impede que uma linha de outro usuário seja retornada mesmo que o código da aplicação tenha um bug e esqueça de filtrar por `user_id`. É descrita pela própria documentação do Supabase como uma camada de "defesa em profundidade" [10].

---

## 6. Modelagem de dados

Duas tabelas próprias (a autenticação em si fica inteiramente a cargo do Supabase Auth):

**`usuarios`**
- `id` (vem do Supabase Auth)
- `nome` (opcional)
- `cidade`, `estado`
- `plano` (`free` / `premium`)
- `criado_em`

**`avaliacoes`**
- `id`, `user_id` (FK)
- `marca`, `modelo`, `ano`, `km`, `condicao`
- `preco` (opcional — preço de referência informado pelo usuário, de qualquer origem; ausente quando ele só quer uma sugestão)
- `preco_fipe`, `preco_ajustado`
- `veredito` (texto gerado pelo agente)
- `criado_em`

Não existe uma coluna `modo` (comprador/vendedor) separada: como esse rótulo é inteiramente derivável da presença de `preco`, guardá-lo à parte seria redundante — e um risco de inconsistência, caso o código de gravação algum dia desincronize os dois valores. Filtros de histórico ("minhas avaliações" vs. "minhas sugestões") continuam possíveis consultando diretamente se `preco` é nulo ou não.

Nenhuma tabela de "problemas conhecidos" é mantida (ver seção 4) — a busca é sempre ao vivo via Tavily. Avaliações feitas por usuários anônimos não tocam o banco de dados; ficam apenas no armazenamento local do navegador até que o usuário opte por criar conta.

Esse desenho segue o princípio da necessidade da Lei Geral de Proteção de Dados (LGPD, Lei nº 13.709/2018), que limita a coleta de dados pessoais ao mínimo necessário para a finalidade do tratamento (Art. 6º, III) [11].

---

## 7. Stack técnica

| Camada | Escolha | Justificativa |
|---|---|---|
| Backend | Python + FastAPI | Pareamento natural com LangChain (Python-first); suporte assíncrono nativo, relevante para chamadas de tool em sequência; documentação de API gerada automaticamente [12] |
| Frontend | React (web) | Padrão de mercado; plataforma inicial escolhida por menor tempo de entrega num prazo de semestre — sem processo de review de loja, deploy simplificado *(decisão de produto)* |
| Banco de dados + Auth + Storage | Supabase | Empacota Postgres, autenticação e armazenamento de arquivos num único serviço gerenciado. Tier gratuito: 500 MB de banco, 50 mil usuários ativos/mês no auth, 1 GB de storage, 5 GB de egress — projetos gratuitos pausam após 1 semana de inatividade [13] |

---

## 8. Modelo de negócio

- **Onboarding:** avaliação livre, sem necessidade de cadastro. Cadastro é exigido apenas para salvar histórico de avaliações/sugestões ou acessar recursos pagos *(decisão de produto)*
- **Monetização:** ainda em definição. O modelo de dados já reserva um campo `plano` (`free`/`premium`) na tabela `usuarios`, permitindo plugar cobrança futuramente sem precisar reestruturar o banco *(decisão de produto)*
- **Plataforma:** web primeiro; app mobile fica como evolução futura, reaproveitando a mesma API *(decisão de produto)*

---

## 9. Referências

1. Raskin, Jef. *The Humane Interface: New Directions for Designing Interactive Systems*. Addison-Wesley, 2000 (síntese: Raskin Center — https://raskincenter.org/jef/humane-interface/).
2. Grupo OLX — *Termos e Condições Gerais de Uso* (27/02/2025), seção 9.2 (veda "realizar web crawling no Site" sem autorização prévia). https://ajuda.olx.com.br/public/Termos_e_Condicoes_de_Uso_OLX_27022025_727855f932.pdf — e Webmotors — *Termos de Uso e Política de Privacidade*, seção 6 (veda "raspagem de dados (crawler) [...] por terceiros"). https://www.webmotors.com.br/seguranca/politica-de-privacidade/
3. GitHub — `deividfortuna/fipe`, biblioteca e API da Tabela FIPE. https://github.com/deividfortuna/fipe
4. LangChain Reference — *Agents* (pacote `langchain-classic`, onde vive o `AgentExecutor`; página indica manutenção limitada a correções de segurança até dezembro de 2026). https://reference.langchain.com/python/langchain-classic/agents
5. LangChain Docs — *Tavily search integration*. https://docs.langchain.com/oss/python/integrations/tools/tavily_search
6. Tavily Docs — *About*. https://docs.tavily.com/documentation/about
7. Supabase Docs — *Password security* (uso de bcrypt e salt). https://supabase.com/docs/guides/auth/password-security
8. OWASP Cheat Sheet Series — *Password Storage Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
9. Supabase — *JWT Signing Keys* (chaves assimétricas e endpoint JWKS). https://supabase.com/features/jwt-signing-keys
10. Supabase Docs — *Row Level Security*. https://supabase.com/docs/guides/database/postgres/row-level-security
11. Presidência da República — Lei nº 13.709, de 14 de agosto de 2018 (LGPD), Art. 6º. https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
12. FastAPI — Documentação oficial. https://fastapi.tiangolo.com/
13. Supabase Docs — *About billing on Supabase* (limites do plano gratuito). https://supabase.com/docs/guides/platform/billing-on-supabase
