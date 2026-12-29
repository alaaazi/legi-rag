import time

import pytest

from legi_rag.domain.references import extract_article_references, extract_case_numbers, normalize_num


def refs(text: str) -> list[tuple[str, str | None]]:
    return [(r.num, r.text.name if r.text else None) for r in extract_article_references(text)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("que dit l'article L. 1234-1 du code du travail ?", [("L1234-1", "Code du travail")]),
        ("l’article 1240 du Code civil", [("1240", "Code civil")]),
        ("art. 700 CPC", [("700", "Code de procédure civile")]),
        ("au titre de l'article 700 du code de procédure civile", [("700", "Code de procédure civile")]),
        ("condamne X sur le fondement de 700 du code de procédure civile", [("700", "Code de procédure civile")]),
        ("Vu les articles 1103 et 1104 du code civil", [("1103", "Code civil"), ("1104", "Code civil")]),
        (
            "Vu les articles L. 1232-1, L. 1235-3 et R. 1234-2 du code du travail",
            [("L1232-1", "Code du travail"), ("L1235-3", "Code du travail"), ("R1234-2", "Code du travail")],
        ),
        ("l'article 1242, alinéa 1er, du code civil", [("1242", "Code civil")]),
        ("article 455, 1er alinéa du code de procédure civile", [("455", "Code de procédure civile")]),
        ("L. 1152-1 du code du travail", [("L1152-1", "Code du travail")]),
        ("l'article 22 de la loi du 6 juillet 1989", [("22", "Loi n° 89-462 du 6 juillet 1989")]),
        ("l'article 3 de la loi n° 85-677 du 5 juillet 1985", [("3", "Loi n° 85-677 du 5 juillet 1985")]),
        ("article 1er de la loi Badinter", [("1er", "Loi n° 85-677 du 5 juillet 1985")]),
        ("article R.* 123-4 du code de l'urbanisme", [("R*123-4", "Code de l'urbanisme")]),
        ("article 1649 A du CGI", [("1649 A", "Code général des impôts")]),
        ("article 63 I du code de procédure pénale", [("63", "Code de procédure pénale")]),
        ("article L. 131-59, II, du code pénal", [("L131-59", "Code pénal")]),
        ("article 706-3 du code de procédure pénale", [("706-3", "Code de procédure pénale")]),
        ("article 9 bis", [("9 bis", None)]),
        ("mon patron me licencie après 5 ans", []),
        ("un délai de 15 jours et 3 mois", []),
    ],
)
def test_extracts_number_and_code(text: str, expected: list[tuple[str, str | None]]) -> None:
    assert refs(text) == expected


def test_same_code_points_to_the_last_one_named() -> None:
    text = "Vu l'article 1103 du code civil ; vu l'article 1231-1 du même code"
    assert refs(text) == [("1103", "Code civil"), ("1231-1", "Code civil")]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # le code nommé sans numéro d'article compte aussi
        (
            "L'article 9 du code civil et le livre VI du code de commerce. L'article L. 681-1 du même code",
            "Code de commerce",
        ),
        # un code non reconnu ne laisse pas la place au précédent
        ("L'article 9 du code civil, le livre II du code minier, puis l'article L. 113-1 du même code", None),
        # le « présent code » d'une citation ne désigne pas forcément le dernier code nommé
        ("L'article 9 du code civil dispose : « l'article L. 123-10 du présent code »", None),
    ],
)
def test_same_code_never_guesses(text: str, expected: str | None) -> None:
    assert refs(text)[-1][1] == expected


def test_explicit_code_replaces_a_deduced_one() -> None:
    [_, reference] = extract_article_references(
        "article 9 du code civil, article 1103 du même code, article 1103 du code civil"
    )
    assert not reference.deduced


@pytest.mark.parametrize(
    "text",
    [
        "l'article 6 de la Convention européenne des droits de l'homme",
        "article 5 du contrat de bail",
        "l'article 12 du règlement (UE) n° 1215/2012",
    ],
)
def test_article_of_an_unknown_text_is_never_attached_to_a_code(text: str) -> None:
    [reference] = extract_article_references(text)
    assert reference.text is None
    assert reference.foreign_text


def test_unknown_text_does_not_swallow_the_next_reference() -> None:
    text = (
        "l'article 6 de la Convention européenne des droits de l'homme "
        "et l'article L. 121-1 du code de la consommation"
    )
    first, second = extract_article_references(text)
    assert first.foreign_text == "Convention européenne des droits de l'homme"
    assert (second.num, second.text and second.text.name) == ("L121-1", "Code de la consommation")


def test_references_are_not_repeated() -> None:
    assert len(refs("l'article 9 du code civil, puis encore l'article 9 du code civil")) == 1


@pytest.mark.parametrize(
    ("raw", "key"),
    [
        ("L. 1234-1", "l1234-1"),
        ("R.* 123-4", "r123-4"),
        ("1er", "1"),
        ("9 bis", "9bis"),
        ("L. 132-1 A", "l132-1a"),
    ],
)
def test_normalize_num(raw: str, key: str) -> None:
    assert normalize_num(raw) == key


def test_case_numbers() -> None:
    text = "Soc., 5 mars 2024, pourvoi n° 22-12.345 ; 2e Civ., n° 19-20.001 ; tél. 01-02.345.67"
    assert extract_case_numbers(text)[:2] == ["22-12.345", "19-20.001"]


@pytest.mark.parametrize(
    "piece",
    [
        "article 1" + " " * 5000,
        "article 1, ",
        "articles 1, 2, ",
        "L. 1-1-1-1",
        "1-",
        "alinéa 1 ",
        "art. 1 du ",
        "9 9 ",
    ],
)
def test_hostile_text_stays_fast(piece: str) -> None:
    text = "articles 1 " + piece * (100_000 // len(piece))
    started = time.perf_counter()
    extract_article_references(text)
    assert time.perf_counter() - started < 3
