# Arquitetura

Complementa o [README](../README.md), que mostra a visão geral e o percurso de uma pergunta ao tutor.

- [Tutor de IA](#tutor-de-ia)
- [Jogo de memória](#jogo-de-memória)
- [Modelo de dados](#modelo-de-dados)
- [Segurança](#segurança)
- [Deploy](#deploy)
- [Decisões técnicas](#decisões-técnicas)

## Tutor de IA

O objetivo é que o leitor consiga explicar a matéria sozinho. Isso traduz-se numa regra simples: cada
resposta tem no máximo três blocos, só um deles de ensino, e termina com uma pergunta.

O prompt é montado em cada turno a partir de camadas independentes:

```mermaid
flowchart TB
    subgraph Fixo
        L01["L0–L1 · identidade e política pedagógica"]
    end
    subgraph Dados["Dados da app"]
        L2["L2 · regime: por gosto ou avaliação"]
        L3["L3 · interesses do leitor"]
        L4["L4 · livro e objetivo"]
        L5["L5 · página e trecho selecionado"]
        L6["L6 · sessão de estudo"]
    end
    ORQ{{"Orquestrador<br/>(código, sem IA)"}} --> L7["L7 · instrução deste turno"]
    L01 --> P["Prompt"]
    Dados --> P
    L7 --> P
    P --> M["Claude + esquema JSON"]
    M --> V{"Composição válida?"}
    V -->|sim| S["Guardar e mostrar"]
    V -->|"não (1 nova tentativa)"| M
```

O orquestrador distingue quatro situações especiais — primeira mensagem sem objetivo definido, fecho
de sessão, pedido de um recurso completo e modo «só ler» — e deixa o resto como conversa livre.

Se a segunda tentativa também falhar as regras, a resposta é mostrada na mesma: uma explicação
imperfeita é melhor do que um erro.

| Ficheiro | Responsabilidade |
|---|---|
| [constitution.py](../backend/app/tutor/constitution.py) | Texto fixo do prompt |
| [prompt_builder.py](../backend/app/tutor/prompt_builder.py) | Montagem das camadas |
| [orchestrator.py](../backend/app/tutor/orchestrator.py) | Instrução de cada turno |
| [blocks_schema.py](../backend/app/tutor/blocks_schema.py) | Esquema JSON e validação |
| [anthropic_client.py](../backend/app/anthropic_client.py) | Só o transporte HTTP |

## Jogo de memória

Cada ronda tem oito cartões do capítulo atual. A IA só é chamada se os cartões guardados não chegarem.

```mermaid
flowchart LR
    R["Nova ronda"] --> D["Até 5 revisões vencidas"]
    D --> N["Cartões novos já guardados"]
    N --> Q{"Chegam a 8?"}
    Q -->|não| IA["IA gera um lote<br/>e fica guardado"] --> J
    Q -->|sim| J["Jogar"]
    J --> A{"Acertou?"}
    A -->|sim| UP["Sobe de caixa<br/>1, 3, 7, 14, 30 dias"]
    A -->|não| ZERO["Volta à caixa 0<br/>10 minutos"]
    UP --> NV["Ajuste do nível"]
    ZERO --> NV
```

O nível de dificuldade vai de 1 a 5, segundo a taxonomia de Bloom (recordar, compreender, aplicar,
analisar, avaliar). Sobe com 7 respostas certas em 8 e desce com 2 ou menos em 6. Só contam as
respostas dadas desde a última mudança, para o nível não oscilar.

Código: [study_game.py](../backend/app/study_game.py).

## Modelo de dados

```mermaid
erDiagram
    BOOKS ||--o{ BOOK_TUTOR_MESSAGES : "conversa"
    BOOKS ||--o{ STUDY_SESSIONS : "sessões"
    STUDY_SESSIONS |o--o{ BOOK_TUTOR_MESSAGES : "agrupa"
    BOOKS |o--o{ LEARNER_EVENTS : "gera"
    STUDY_SESSIONS |o--o{ LEARNER_EVENTS : "contexto"
    STUDIES |o--o{ BOOKS : "apoia-se em"
    STUDIES ||--o{ STUDY_CARDS : "cartões"
    STUDY_CARDS ||--o{ STUDY_CARD_REVIEWS : "respostas"
    PROJECTS |o--o{ TODO_LISTS : "tarefas"

    BOOKS {
        string id PK
        string user_id
        string learning_goal
        json highlights
        json page_notes
    }
    BOOK_TUTOR_MESSAGES {
        string id PK
        string book_id FK
        string role
        json blocks
        json meta
    }
    STUDY_SESSIONS {
        string id PK
        string book_id FK
        datetime closed_at
    }
    LEARNER_EVENTS {
        string id PK
        string verb
        json object
    }
    STUDIES {
        string id PK
        string user_id
        json chapters
        json notes
        json game
    }
    STUDY_CARDS {
        string id PK
        string study_id FK
        int level
        int box
        datetime next_review_at
    }
    STUDY_CARD_REVIEWS {
        string id PK
        string card_id FK
        bool correct
    }
    PROJECTS {
        string id PK
        string user_id
        json tech_stack
    }
    TODO_LISTS {
        string id PK
        string project_id FK
        json items
    }
```

O diagrama mostra só os campos principais. Ficam de fora `quotes` e `learner_profile`, que não têm
relações. Os utilizadores vivem no Firebase; aqui guarda-se apenas o seu identificador, em `user_id`.

## Segurança

- A API valida o token do Firebase em todas as rotas de dados.
- Os recursos são procurados por `id` **e** dono. Um recurso alheio devolve 404, tal como um que não
  existe, para não revelar que existe.
- A chave da IA e a do Firebase Admin existem só no servidor, fora do repositório.
- A escolha múltipla é corrigida no servidor.
- Os ficheiros enviados têm limite de tamanho e têm de começar pela assinatura de um PDF.

A configuração do Firebase em `src/firebase/config.js` é pública por natureza: identifica o projeto,
não dá acesso a dados.

## Deploy

```mermaid
flowchart LR
    DEV["Commit em main"] -->|"hook post-commit"| BARE["Repositório git<br/>no servidor"]
    BARE -->|"hook post-receive"| BUILD["docker compose up --build"]
    BUILD --> MIG["Migrações Alembic"] --> RUN["App em produção"]
    DEV -->|"push / pull request"| CI["GitHub Actions<br/>testes + build"]
```

O deploy e o CI são independentes: o CI avisa quando algo falha, mas não bloqueia o deploy.

## Decisões técnicas

| Decisão | Porquê | O que custa |
|---|---|---|
| PostgreSQL em vez de Firestore, usado na primeira versão | Relações e migrações, com a lógica num só sítio | Um servidor para manter |
| Firebase só para autenticação | Não guardar palavras-passe | Dependência externa no login |
| Resposta da IA em blocos com esquema | Permite validar e desenhar cada tipo de bloco | Sem streaming |
| Orquestrador em código | Comportamento previsível e testável sem chamar a IA | Cada situação nova exige código |
| JSONB para listas pequenas, tabelas para o que cresce | Menos junções nas notas; a conversa cresce sem reescrever o livro | O PATCH substitui a lista inteira |
| Deploy por `git push`, sem serviço externo | Simples e barato para uma pessoa | O CI não trava um deploy com erros |
| Modo demo fora de `backend/` | Não há como desligar o login em produção por engano | Tem de acompanhar as mudanças da API |

Os testes usam SQLite em memória, por serem rápidos. Não cobrem diferenças específicas do PostgreSQL.
