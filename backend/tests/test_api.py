"""Contrato HTTP: autenticação, posse dos recursos e pipeline do tutor."""
import httpx
import pytest

from app import study_game
from app.models import LearnerEvent
from app.routers import tutor

GOOD = {"blocos": [{"tipo": "pergunta", "texto": "porquê?", "estilo": "aberta"}], "meta": {"movimento": "sondar"}}
BAD = {"blocos": [{"tipo": "resumo", "texto": "sem pergunta"}], "meta": {}}


@pytest.fixture
def book(client, login):
    login("ana")
    return client.post("/api/books", json={"title": "Livro", "learningGoal": "aprender"}).json()


@pytest.fixture
def model(monkeypatch):
    """Substitui a chamada à IA: devolve `replies` por ordem e regista os pedidos."""
    calls, replies = [], []

    def fake(**kwargs):
        calls.append(kwargs)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(tutor, "anthropic_call", fake)
    monkeypatch.setattr(study_game, "anthropic_call", fake)
    return calls, replies


@pytest.mark.parametrize("path", ["books", "projects", "studies", "quotes", "todos"])
def test_requests_without_token_are_rejected(client, path):
    assert client.get(f"/api/{path}").status_code == 401


def test_one_user_cannot_reach_another_users_book(client, login, book):
    login("rui")
    url = f"/api/books/{book['id']}"
    assert client.get("/api/books").json() == []
    assert client.patch(url, json={"title": "x"}).status_code == 404
    assert client.get(f"{url}/pdf").status_code == 404
    assert client.get(f"{url}/tutor/messages").status_code == 404
    assert client.delete(url).status_code == 404


def test_upload_rejects_files_that_are_not_pdf(client, book):
    response = client.post(f"/api/books/{book['id']}/pdf", files={"file": ("a.pdf", b"<html>")})
    assert response.status_code == 400


def ask(client, book):
    return client.post(
        f"/api/books/{book['id']}/tutor/messages", json={"content": "Explica", "page": 3, "pageText": "texto da página"}
    )


def test_tutor_answers_and_records_the_turn(client, db, book, model):
    calls, replies = model
    replies.append(GOOD)
    response = ask(client, book)
    assert response.status_code == 201
    assert response.json()["blocks"] == GOOD["blocos"]
    assert "texto da página" in calls[0]["system"]
    assert db.query(LearnerEvent).one().object == GOOD["meta"]
    assert [m["role"] for m in client.get(f"/api/books/{book['id']}/tutor/messages").json()] == ["user", "assistant"]


def test_tutor_retries_once_naming_the_violation(client, book, model):
    calls, replies = model
    replies += [BAD, GOOD]
    assert ask(client, book).json()["blocks"] == GOOD["blocos"]
    assert len(calls) == 2
    assert "<correcao>" in calls[1]["system"]


def test_tutor_failure_becomes_502(client, book, model):
    model[1].append(httpx.ConnectError("sem rede"))
    assert ask(client, book).status_code == 502


def test_round_reuses_saved_cards_instead_of_calling_the_model(client, login, model):
    calls, replies = model
    login("ana")
    study = client.post("/api/studies", json={"title": "Redes"}).json()
    replies.append({"cartoes": [{"tipo": "flashcard", "frente": f"P{i}", "verso": "R"} for i in range(8)]})
    url = f"/api/studies/{study['id']}/game/round"
    assert client.post(url).json()["generated"] == 8
    assert client.post(url).json()["generated"] == 0
    assert len(calls) == 1
