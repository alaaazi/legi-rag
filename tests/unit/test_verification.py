from builders import passage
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
