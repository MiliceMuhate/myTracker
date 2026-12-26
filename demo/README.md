# Modo demo

`npm run demo` arranca a API em `localhost:8010` e o frontend em `localhost:5180`.

É o código real de `src/` e `backend/app/`, com três substituições:

| O quê | Em produção | Na demo |
|---|---|---|
| Base de dados | PostgreSQL | SQLite temporário, recriado em cada arranque |
| Login | Firebase | Utilizador fixo |
| IA | Claude | Respostas escritas à mão em [content.py](content.py) |

A API da demo não tem autenticação, por isso só aceita ligações do próprio computador.
Para mudar as portas, usa `DEMO_API_PORT` e `DEMO_WEB_PORT`.
