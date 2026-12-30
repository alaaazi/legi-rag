"""Dates écrites dans un texte : « 10 décembre 2026 », « 1er octobre », « octobre 2016 », « 28/12/2026 »."""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Iterable
from typing import NamedTuple

from .quantities import fold

_MONTH_NAMES = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
]  # fmt: skip
_MONTHS = {fold(name): number for number, name in enumerate(_MONTH_NAMES, 1)}
_NAMES = "|".join(_MONTHS)
_DATE_RE = re.compile(
    rf"(?<!\d)(?:(?P<day>\d{{1,2}}|premier)(?: ?er)? )?(?P<name>{_NAMES})\b(?: (?P<year>\d{{4}})(?!\d))?"
    r"|(?<!\d)(?P<d>\d{1,2})/(?P<m>\d{1,2})/(?P<y>\d{4})(?!\d)"
    r"|(?<!\d)(?P<iso_y>\d{4})-(?P<iso_m>\d{2})-(?P<iso_d>\d{2})(?!\d)"
)


class PartialDate(NamedTuple):
    """Une date telle qu'elle est écrite : le jour ou l'année peuvent manquer."""

    day: int | None
    month: int
    year: int | None

    @classmethod
    def of(cls, date: dt.date) -> PartialDate:
        return cls(date.day, date.month, date.year)

    @property
    def label(self) -> str:
        day = "1er" if self.day == 1 else self.day
        return " ".join(str(part) for part in (day, _MONTH_NAMES[self.month - 1], self.year) if part)


def extract_dates(text: str) -> set[PartialDate]:
    """Une année seule ou un mois seul n'est pas une date."""
    found: set[PartialDate] = set()
    for match in _DATE_RE.finditer(fold(text)):
        g = match.groupdict()
        if g["name"]:
            day = 1 if g["day"] == "premier" else int(g["day"]) if g["day"] else None
            date = PartialDate(day, _MONTHS[g["name"]], int(g["year"]) if g["year"] else None)
        else:
            date = PartialDate(*(int(g[a] or g[b]) for a, b in (("d", "iso_d"), ("m", "iso_m"), ("y", "iso_y"))))
        exists = (date.day is None or 1 <= date.day <= 31) and 1 <= date.month <= 12
        if exists and (date.day or date.year):
            found.add(date)
    return found


def is_supported(date: PartialDate, known: Iterable[PartialDate]) -> bool:
    """Vrai si une date connue dit la même chose.

    Un jour absent de la date connue ne peut pas être ajouté. L'année, elle, est souvent sous-entendue.
    """
    return any(
        date.month == k.month
        and date.day in (None, k.day)
        and (None in (date.year, k.year) or date.year == k.year)
        for k in known
    )
