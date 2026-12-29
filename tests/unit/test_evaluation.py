from evaluation.run import judge, load, metrics, rank

from builders import TRAVAIL, passage
from legi_rag.assistant.models import Answer, AnswerStatus, CitedSource
from legi_rag.domain.codes import BY_ID

NOTICE = passage("L1234-1", "Un mois.")
CASE = {"attendu": "repond", "articles": ["L1234-1"], "contient": [["un mois", "1 mois"]]}


def answer(text: str, status: AnswerStatus = AnswerStatus.ANSWERED) -> Answer:
    return Answer(status, text, [CitedSource(1, NOTICE)])


def test_rank_needs_the_right_code() -> None:
    assert rank([NOTICE], TRAVAIL, ["L. 1234-1"]) == 1
    assert rank([NOTICE], "LEGITEXT000006070721", ["L1234-1"]) is None


def test_metrics() -> None:
    result = metrics([1, 2, None, 4])
    assert (result["rang 1"], result["rang ≤ 3"], result["rang ≤ 8"]) == (0.25, 0.5, 0.75)


def test_judge() -> None:
    assert judge(CASE, answer("Un mois [1].")) == []
    assert judge(CASE, answer("Deux mois [1].")) == ["ne dit pas « un mois / 1 mois »"]
    assert judge({"attendu": "abstention"}, answer("Un mois [1]."))
    assert judge({"attendu": "abstention"}, answer("", AnswerStatus.NO_SOURCE)) == []


def test_question_sets_are_well_formed() -> None:
    questions = load("questions_recherche.jsonl")
    assert len({q["question"] for q in questions}) == len(questions)
    assert all(q["text_id"] in BY_ID and q["articles"] and q["jeu"] in ("test", "reglage") for q in questions)
    assert {c["attendu"] for c in load("questions_reponses.jsonl")} == {"repond", "abstention"}
