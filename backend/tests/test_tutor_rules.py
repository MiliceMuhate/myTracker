"""Regras determinísticas do tutor: composição dos blocos e orquestrador."""
from types import SimpleNamespace

import pytest

from app.tutor.blocks_schema import serialize_blocks_to_text, validate_composition
from app.tutor.orchestrator import plan_turn

RESUMO = {"tipo": "resumo", "texto": "a"}
LISTA = {"tipo": "lista", "itens": []}
CITACAO = {"tipo": "citacao", "page": 1, "excerto": "x"}
PERGUNTA = {"tipo": "pergunta", "texto": "porquê?", "estilo": "aberta"}


@pytest.mark.parametrize(
    "blocks, options, valid",
    [
        ([RESUMO, CITACAO, PERGUNTA], {}, True),
        ([], {}, False),
        ([RESUMO], {}, False),  # falta a pergunta final
        ([PERGUNTA, RESUMO], {}, False),  # a pergunta não é o último bloco
        ([RESUMO, LISTA, PERGUNTA], {}, False),  # dois blocos de ensino
        ([RESUMO, CITACAO, CITACAO, PERGUNTA], {}, False),  # mais de três blocos
        ([RESUMO, CITACAO, CITACAO, PERGUNTA], {"allow_many": True}, True),
        ([RESUMO], {"require_terminal": False}, True),
    ],
)
def test_validate_composition(blocks, options, valid):
    ok, reason = validate_composition(blocks, **options)
    assert ok is valid
    assert (reason is None) is valid


def test_history_keeps_the_question_that_was_asked():
    assert "porquê?" in serialize_blocks_to_text([RESUMO, PERGUNTA])


def plan(goal="passar no exame", mode=None, first=False, action=None):
    session = SimpleNamespace(mode=mode) if mode else None
    return plan_turn(book=SimpleNamespace(learning_goal=goal), session=session, is_first_message=first, action=action)


def test_first_message_without_goal_asks_for_it():
    assert "primeira mensagem" in plan(goal=" ", first=True)[0]
    assert "conversa livre" in plan(goal="ter boas notas", first=True)[0]


def test_closing_wins_over_onboarding():
    assert plan(goal="", first=True, action="fechar_sessao")[0].startswith("fecho de sessão")


def test_turn_exceptions():
    assert plan(action="recurso")[1:] == (True, True)
    assert plan(mode="so_ler")[1:] == (False, True)
    assert plan()[1:] == (False, False)
