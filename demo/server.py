"""Servidor do modo demo — corre a API REAL com dados fictícios, sem Firebase
nem chave da Anthropic. Uso normal: `npm run demo` (ver demo/README.md).

Só três coisas mudam em relação a produção:
- a base de dados é um SQLite temporário, recriado a cada arranque;
- `get_current_uid` é substituído por um utilizador fixo (sem login);
- a chamada ao modelo é substituída por respostas escritas à mão.

Vive fora de `backend/` de propósito: não entra na imagem Docker e nada em
`app/` o importa, por isso não há forma de activar isto em produção.
"""

import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(tempfile.mkdtemp(prefix="mytracker-demo-"))
PORT = int(os.environ.get("DEMO_API_PORT", "8010"))
WEB_PORT = os.environ.get("DEMO_WEB_PORT", "5180")

# Antes de importar `app`: as variáveis de ambiente ganham ao backend/.env,
# por isso a demo nunca toca na base de dados nem nas credenciais reais.
os.environ.update(
    DATABASE_URL=f"sqlite:///{(DATA_DIR / 'demo.db').as_posix()}",
    PDF_STORAGE_DIR=str(DATA_DIR / "pdfs"),
    CORS_ORIGINS=f"http://localhost:{WEB_PORT}",
    ANTHROPIC_API_KEY="",
    ANTHROPIC_WORKSPACE_ID="",
    FIREBASE_CREDENTIALS_PATH="",
)
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "demo")]

import uvicorn  # noqa: E402

import content  # noqa: E402
from app import models, study_game  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.deps import get_current_uid  # noqa: E402
from app.main import app  # noqa: E402
from app.routers import tutor as tutor_router  # noqa: E402
from app.storage import pdf_path  # noqa: E402
from app.tutor.blocks_schema import serialize_blocks_to_text  # noqa: E402

UID = "demo-user"


def fake_tutor_call(*, system: str, messages: list[dict], schema: dict, max_tokens: int = 2048) -> dict:
    """Mesma assinatura e mesmo formato de saída que anthropic_client.call()."""
    instruction = re.search(r"<instrucao_de_turno>(.*?)</instrucao_de_turno>", system, re.S)
    if instruction and instruction.group(1).startswith("fecho de sessão"):
        blocks = content.TUTOR_CLOSING
    else:
        question = messages[-1]["content"].lower()
        blocks = next(
            (reply for words, reply in content.TUTOR_REPLIES if any(w in question for w in words)),
            content.TUTOR_DEFAULT,
        )
    return {
        "blocos": blocks,
        "meta": {
            "movimento": "demo",
            "fontes": {"livro": True, "conhecimentoGeral": False, "interpretacao": False},
        },
    }


def fake_cards_call(*, system: str, messages: list[dict], schema: dict, max_tokens: int = 4096) -> dict:
    """Devolve os cartões escritos à mão; quando se esgotam, repete-os como
    variantes, porque o backend rejeita (e bem) perguntas já existentes."""
    prompt = messages[-1]["content"]
    cards = []
    for card in content.CARDS:
        front, n = card["frente"], 2
        while f"- {front}\n" in prompt:
            front, n = f"{card['frente']} (variante {n})", n + 1
        cards.append({**card, "frente": front})
    return {"cartoes": cards}


def seed() -> None:
    Base.metadata.create_all(engine)
    now = datetime.now(timezone.utc)
    with SessionLocal() as db:
        studies = [models.Study(user_id=UID, **s) for s in content.STUDIES]
        projects = [models.Project(user_id=UID, **p) for p in content.PROJECTS]
        db.add_all(studies + projects)
        db.flush()

        books = [models.Book(user_id=UID, **b) for b in content.BOOKS]
        books[0].study_id = studies[0].id
        books[0].has_pdf = True
        books[0].pdf_original_name = "estruturas-de-dados.pdf"
        books[0].total_pages = len(content.PDF_PAGES)
        db.add_all(books)
        db.flush()
        pdf_path(books[0].id).write_bytes(content.build_pdf(content.PDF_PAGES))

        db.add_all(models.Quote(user_id=UID, **q) for q in content.QUOTES)
        for i, todo in enumerate(content.TODOS):
            db.add(models.TodoList(user_id=UID, project_id=projects[0].id if i == 0 else None, **todo))

        session = models.StudySession(user_id=UID, book_id=books[0].id, goal="perceber tabelas de dispersão")
        db.add(session)
        db.flush()
        question, answer = content.TUTOR_HISTORY
        db.add(models.BookTutorMessage(
            book_id=books[0].id, role="user", content=question, page=1,
            session_id=session.id, created_at=now - timedelta(minutes=5),
        ))
        db.add(models.BookTutorMessage(
            book_id=books[0].id, role="assistant", content=serialize_blocks_to_text(answer),
            blocks=answer, session_id=session.id, created_at=now - timedelta(minutes=4),
        ))
        db.commit()


tutor_router.anthropic_call = fake_tutor_call
study_game.anthropic_call = fake_cards_call
app.dependency_overrides[get_current_uid] = lambda: UID

if __name__ == "__main__":
    seed()
    # Só localhost: esta API não tem autenticação.
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
