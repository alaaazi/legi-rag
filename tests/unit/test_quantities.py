import time

import pytest

from legi_rag.assistant.quantities import extract_quantities


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("un délai de quinze jours", {(15, "jour")}),
        ("**15 jours** calendaires", {(15, "jour")}),
        ("quinze (15) jours", {(15, "jour")}),
        ("trois ans d'emprisonnement et 45 000 € d'amende", {(3, "an"), (45000, "euro")}),
        ("quarante-cinq mille euros", {(45000, "euro")}),
        ("vingt-quatre heures", {(24, "heure")}),
        ("quatre-vingt-dix jours", {(90, "jour")}),
        ("quatre-vingts ans", {(80, "an")}),
        ("soixante et onze ans", {(71, "an")}),
        ("cent vingt jours", {(120, "jour")}),
        ("deux ou quinze jours", {(2, "jour"), (15, "jour")}),
        ("vingt et trente ans", {(20, "an"), (30, "an")}),
        ("mille deux cents euros", {(1200, "euro")}),
        ("Il en a quinze. Les jours passent", set()),
        ("➀ jours, ² mois, ٣ ans", {(2, "mois"), (3, "an")}),
        ("de 6 à 11 ans", {(6, "an"), (11, "an")}),
        ("cinq années", {(5, "an")}),
        ("2,5 % ou dix pour cent", {(2.5, "%"), (10, "%")}),
        ("l'article 538 et la loi du 17 juin 2008", set()),
        ("huit personnes, tous les mois", set()),
    ],
)
def test_quantities(text: str, expected: set[tuple[float, str]]) -> None:
    assert set(extract_quantities(text)) == expected


@pytest.mark.parametrize("pattern", ["un et ", "1,", "vingt-", "1 000 ", "( 1 ) "])
def test_hostile_text_is_read_in_linear_time(pattern: str) -> None:
    started = time.perf_counter()
    extract_quantities(pattern * 20_000)
    assert time.perf_counter() - started < 2
