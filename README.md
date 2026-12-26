# MyTracker

[![CI](https://github.com/MiliceMuhate/portifolio/actions/workflows/ci.yml/badge.svg)](https://github.com/MiliceMuhate/portifolio/actions/workflows/ci.yml)

Aplicação web de estudo com um **tutor de IA que acompanha a leitura**. Abres um PDF, fazes uma
pergunta, e o tutor responde a partir da página que estás a ler — e devolve-te uma pergunta, para
confirmar que percebeste. À volta disso, a app gere livros, estudos, projetos e tarefas.

![Leitor de PDF com o tutor de IA a explicar colisões em tabelas de dispersão](docs/img/tutor.png)

<sub>Capturas do modo demo: os dados são fictícios e as respostas do tutor foram escritas à mão.</sub>

## O que mostra este projeto

- **IA com regras verificáveis.** O modelo responde em JSON com um esquema fixo. O backend valida a
  resposta e, se ela violar as regras pedagógicas, pede uma correção indicando o erro.
- **Decisões no código, não no modelo.** Um orquestrador determinístico escolhe o objetivo de cada
  resposta; a IA só a escreve.
- **Custo controlado.** O jogo de memória guarda os cartões gerados e só volta a chamar a IA quando
  faltam.
- **Produto completo.** Frontend, API, base de dados, autenticação, migrações, testes e deploy num
  servidor próprio com Docker.

## Arquitetura

```mermaid
flowchart LR
    U([Utilizador]) --> SPA

    subgraph Browser
        SPA["Vue 3 + Pinia<br/>leitor pdf.js"]
    end

    subgraph VPS["Servidor próprio (Docker Compose)"]
        NGINX["Nginx<br/>ficheiros estáticos + proxy /api"]
        API["FastAPI"]
        DB[("PostgreSQL")]
        PDF[["Volume de PDFs"]]
    end

    AUTH["Firebase Auth"]
    LLM["Claude<br/>API da Anthropic via AWS"]

    SPA -->|"login"| AUTH
    SPA -->|"REST + token"| NGINX --> API
    API -->|"valida o token"| AUTH
    API --> DB
    API --> PDF
    API -->|"HTTPS, chave só no servidor"| LLM
```

O browser nunca fala com a IA nem com a base de dados: tudo passa pela API, que valida o token e
confirma que o recurso pertence a quem o pede.

### O que acontece quando fazes uma pergunta

```mermaid
sequenceDiagram
    actor L as Leitor
    participant F as Frontend
    participant A as API
    participant O as Orquestrador
    participant C as Claude

    L->>F: pergunta (e trecho selecionado)
    F->>A: pergunta + texto da página
    A->>O: que resposta faz falta agora?
    O-->>A: instrução do turno
    A->>C: prompt em camadas + esquema JSON
    C-->>A: blocos + metadados
    A->>A: valida a composição dos blocos
    opt resposta fora das regras
        A->>C: repete, indicando a violação
        C-->>A: resposta corrigida
    end
    A->>A: guarda a conversa e regista o evento
    A-->>F: blocos (resumo, analogia, quiz...)
    F-->>L: explicação + pergunta de volta
```

O modelo de dados, o deploy, o jogo de memória e as decisões técnicas estão em
**[docs/ARQUITETURA.md](docs/ARQUITETURA.md)**.

## Experimentar em 2 minutos

O modo demo corre a app e a API reais com dados fictícios, **sem conta, sem chaves e sem Docker**.
Precisas de Node 20+ e Python 3.12+.

```bash
git clone https://github.com/MiliceMuhate/portifolio.git
cd portifolio
npm ci
python -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt      # Linux / macOS
backend\.venv\Scripts\pip install -r backend\requirements.txt  # Windows
npm run demo
```

Abre <http://localhost:5180> e experimenta:

1. **Livros → Estruturas de Dados na Prática → Tutor**, e pergunta por «colisões» ou pede um «exemplo».
2. **Estudos → Estruturas de Dados**, e joga uma ronda do jogo de memória.

Para correr a app com Firebase e IA reais, segue [backend/README.md](backend/README.md).

## Mais ecrãs

| Jogo de memória com repetição espaçada | Dashboard |
|---|---|
| ![Jogo de memória](docs/img/jogo-de-memoria.png) | ![Dashboard](docs/img/dashboard.png) |

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Frontend | Vue 3 (Composition API), Pinia, Vue Router, Tailwind CSS, pdf.js, Vite |
| Backend | Python, FastAPI, SQLAlchemy, Alembic, Pydantic |
| Dados | PostgreSQL (JSONB para listas pequenas) |
| Autenticação | Firebase Auth (email e Google) |
| IA | Claude, com saída estruturada por JSON Schema |
| Infraestrutura | Docker Compose, Nginx, deploy por `git push`, GitHub Actions |

## Testes

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Cobrem o que mais custaria partir: isolamento entre utilizadores, validação e nova tentativa do
tutor, repetição espaçada e nível adaptativo. Correm em cada push, juntamente com o build do
frontend.

## Estrutura

```
src/              frontend Vue (views, components, stores)
backend/app/      API: rotas, modelos e regras de negócio
backend/app/tutor/  tutor: regras, prompt em camadas, orquestrador, validação
backend/tests/    testes
backend/alembic/  migrações
demo/             modo demo (fora da imagem de produção)
deploy/, nginx/   configuração do servidor
docs/             arquitetura e imagens
.claude/          documentação de trabalho usada com o Claude Code
```

## Limitações e próximos passos

- O tutor conhece a página aberta, não o livro inteiro. O próximo passo é indexar o PDF no upload.
- A resposta chega de uma vez, sem streaming.
- O frontend ainda não tem testes automatizados.

## Autoria

Desenvolvido por [Milice Muhate](https://github.com/MiliceMuhate), com apoio do Claude Code.
