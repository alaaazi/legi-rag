import datetime as dt
from dataclasses import replace

from builders import passage
from legi_rag.assistant.dates import PartialDate
from legi_rag.assistant.verification import cited_numbers, find_problems

SOURCES = [
    passage("L1234-1", "Le salarié a droit à un préavis d'un mois, sous réserve de l'article L. 1234-5."),
    passage("L1237-1", "En cas de démission, l'existence et la durée du préavis sont fixées par la loi."),
]


def test_correct_answer_passes() -> None:
    text = "Selon l'article L. 1234-1, « Le salarié a droit à un préavis d’un mois » [1]. Voir L. 1234-5 [1, 2]."
    assert find_problems(text, SOURCES) == []
    assert cited_numbers(text) == [1, 2]


def test_answer_without_citation_is_refused() -> None:
    assert find_problems("Le préavis est d'un mois.", SOURCES) == ["aucune source n'est citée au format [n]"]


def test_unknown_source_number_is_refused() -> None:
    assert find_problems("Un mois [7].", SOURCES) == ["la source [7] n'existe pas"]


def test_invented_article_is_refused() -> None:
    [problem] = find_problems("L'article L. 9999-1 du code du travail le prévoit [1].", SOURCES)
    assert "L9999-1" in problem


def test_real_number_in_the_wrong_code_is_refused() -> None:
    [problem] = find_problems("Selon l'article L. 1234-1 du code de la route [1].", SOURCES)
    assert "Code de la route" in problem


def test_invented_case_is_refused() -> None:
    [problem] = find_problems("La Cour l'a jugé (pourvoi n° 22-12.345) [1].", SOURCES)
    assert "22-12.345" in problem


def test_duration_absent_from_the_sources_is_refused() -> None:
    assert find_problems("Le préavis est de **3 mois** [1].", SOURCES) == [
        "« 3 mois » ne figure dans aucune source"
    ]


def test_duration_from_the_sources_or_the_question_is_accepted() -> None:
    text = "Après 6 ans d'ancienneté, le préavis est de 1 mois [1]."
    assert find_problems(text, SOURCES, "J'ai six ans d'ancienneté, quel préavis ?") == []


def test_copied_source_tags_are_refused() -> None:
    [problem] = find_problems('Un mois [1]. <source n="1">', SOURCES)
    assert "balises" in problem


def test_altered_quote_is_refused() -> None:
    [problem] = find_problems("« Le salarié a droit à un long préavis » [1].", SOURCES)
    assert "mot pour mot" in problem


def test_shortened_quote_is_accepted() -> None:
    assert find_problems("« Le salarié a droit […] sous réserve de l'article L. 1234-5 » [1].", SOURCES) == []


QUESTION = "Le jugement m'a été notifié le 10 décembre 2026. Quel est mon dernier jour pour faire appel ?"


def test_date_absent_from_the_sources_and_the_question_is_refused() -> None:
    [problem] = find_problems("Le dernier jour est le **29 décembre 2026** [1].", SOURCES, QUESTION)
    assert "29 décembre 2026" in problem


def test_dates_from_the_question_and_the_sources_are_accepted() -> None:
    decision = replace(passage("1240", "Texte applicable depuis le 1er octobre 2016."), date=dt.date(2024, 4, 4))
    text = "Notifié le 10 décembre 2026, arrêt du 4 avril 2024, règle d'octobre 2016 [1]."
    assert find_problems(text, [decision], QUESTION) == []


def test_today_given_as_a_deadline_is_refused() -> None:
    today = PartialDate.of(dt.date.today())
    [problem] = find_problems(f"Le dernier jour est le {today.label} [1].", SOURCES, "Quel délai ?")
    assert today.label in problem
