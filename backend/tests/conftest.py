import os
import tempfile

# Antes de importar `app`: nunca usar a base de dados nem as chaves do .env.
_tmp = tempfile.mkdtemp(prefix="mytracker-tests-")
os.environ.update(
    DATABASE_URL="sqlite://",
    PDF_STORAGE_DIR=_tmp,
    ANTHROPIC_API_KEY="",
    ANTHROPIC_WORKSPACE_ID="",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import models  # noqa: E402,F401
from app.database import Base  # noqa: E402
from app.deps import get_current_uid, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, autoflush=False)() as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db):
    """Cliente sem autenticação; usar `login` para escolher o utilizador."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def login(client):
    def _login(uid: str):
        app.dependency_overrides[get_current_uid] = lambda: uid

    return _login
