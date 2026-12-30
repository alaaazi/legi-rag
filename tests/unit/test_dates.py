import datetime as dt

import pytest

from legi_rag.assistant.dates import PartialDate, extract_dates, is_supported


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("le 10 décembre 2026", {PartialDate(10, 12, 2026)}),
        ("le **1er** octobre 2016", {PartialDate(1, 10, 2016)}),
        ("le premier janvier 2027", {PartialDate(1, 1, 2027)}),
        ("le 1ᵉʳ\u00a0août\u00a02026", {PartialDate(1, 8, 2026)}),
        ("le 15 décembre", {PartialDate(15, 12, None)}),
        ("depuis octobre 2016", {PartialDate(None, 10, 2016)}),
        ("le 28/12/2026 et le 2026-12-29", {PartialDate(28, 12, 2026), PartialDate(29, 12, 2026)}),
        ("dans les deux mois, article 15, en 2025", set()),
        ("pourvoi n° 22-12.345, le 99/99/2026", set()),
    ],
)
def test_dates(text: str, expected: set[PartialDate]) -> None:
    assert extract_dates(text) == expected


KNOWN = [PartialDate.of(dt.date(2026, 12, 10)), PartialDate(15, 9, None), PartialDate(None, 3, 2010)]


@pytest.mark.parametrize(
    ("date", "supported"),
    [
        (PartialDate(10, 12, 2026), True),
        (PartialDate(10, 12, None), True),  # moins précise que la source
        (PartialDate(None, 12, 2026), True),
        (PartialDate(15, 9, 2026), True),  # la question sous-entend l'année
        (PartialDate(11, 12, 2026), False),
        (PartialDate(10, 12, 2025), False),
        (PartialDate(4, 3, 2010), False),  # la source ne donne pas le jour
    ],
)
def test_a_date_is_supported_when_a_known_date_says_as_much(date: PartialDate, supported: bool) -> None:
    assert is_supported(date, KNOWN) is supported


def test_label() -> None:
    assert PartialDate(1, 8, 2026).label == "1er août 2026"
    assert PartialDate(None, 12, 2026).label == "décembre 2026"


@pytest.mark.parametrize("pattern", ["1 ", "10 décembre ", "1/", "12-"])
def test_hostile_text_is_read_quickly(pattern: str) -> None:
    extract_dates(pattern * 50_000)
