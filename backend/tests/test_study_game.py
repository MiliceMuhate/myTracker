"""Repetição espaçada (Leitner) e nível adaptativo."""
from datetime import timedelta

import pytest

from app import study_game
from app.models import Study, StudyCard


@pytest.fixture
def study(db):
    study = Study(user_id="ana", title="Redes", chapters=[{"id": "c1", "title": "TCP"}], game={"level": 2})
    db.add(study)
    db.commit()
    return study


def add_card(db, study, **fields):
    card = StudyCard(**{"user_id": "ana", "study_id": study.id, "chapter_id": "c1", "kind": "flashcard",
                        "level": 2, "front": "f", "back": "b", **fields})
    db.add(card)
    db.commit()
    return card


def answer(db, study, results):
    card = add_card(db, study)
    return [study_game.record_answer(db, study, card, correct, None) for correct in results]


def test_correct_answer_moves_card_up_and_error_resets_it(db, study):
    card = add_card(db, study, box=2)
    study_game.record_answer(db, study, card, True, None)
    assert card.box == 3
    assert card.next_review_at - card.last_reviewed_at == timedelta(days=7)

    study_game.record_answer(db, study, card, False, None)
    assert card.box == 0
    assert card.next_review_at - card.last_reviewed_at == timedelta(minutes=10)


def test_level_goes_up_with_seven_out_of_eight(db, study):
    changes = answer(db, study, [False] + [True] * 7)
    assert changes[-1] == "subiu"
    assert study_game.current_level(study) == 3


def test_level_goes_down_with_two_out_of_six(db, study):
    changes = answer(db, study, [True, True] + [False] * 4)
    assert changes[-1] == "desceu"
    assert study_game.current_level(study) == 1


def test_answers_before_a_level_change_do_not_count(db, study):
    answer(db, study, [False] + [True] * 7)
    assert answer(db, study, [True]) == [None]


@pytest.mark.parametrize("progress, level", [(0, 1), (34, 2), (100, 3)])
def test_initial_level_comes_from_progress_and_never_above_three(progress, level):
    assert study_game.current_level(Study(progress=progress)) == level


def test_round_reserves_space_for_new_cards(db, study):
    past = study_game._now() - timedelta(days=1)
    for i in range(8):
        add_card(db, study, front=f"revisão {i}", times_seen=1, next_review_at=past)
    for i in range(8):
        add_card(db, study, front=f"novo {i}")
    cards, _, missing = study_game.pick_round(db, study)
    assert (len(cards), missing) == (8, 0)
    assert sum(c.times_seen > 0 for c in cards) == 5


@pytest.mark.parametrize("options, correct", [(["a", "a", "b"], 0), (["a", "b"], 0), (["a", "b", "c"], 7)])
def test_malformed_ai_cards_are_rejected(options, correct):
    raw = {"tipo": "escolha_multipla", "frente": "?", "opcoes": options, "correta": correct}
    assert study_game._clean_card(raw) is None


def test_shuffling_options_keeps_the_right_answer():
    raw = {"tipo": "escolha_multipla", "frente": "?", "opcoes": ["a", "b", "c", "d"], "correta": 2}
    card = study_game._clean_card(raw)
    assert card["options"][card["correct_index"]] == "c"
