"""Durées, montants et taux écrits dans un texte juridique, en chiffres ou en lettres.

« quinze jours », « 15 jours » et « deux ou quinze jours » contiennent tous (15, jour).
"""

from __future__ import annotations

import re
import unicodedata

_WORDS = {
    word: value
    for value, words in {
        1: "un une", 2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six", 7: "sept", 8: "huit", 9: "neuf",
        10: "dix", 11: "onze", 12: "douze", 13: "treize", 14: "quatorze", 15: "quinze", 16: "seize",
        20: "vingt vingts", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante", 100: "cent cents",
        1000: "mille",
    }.items()
    for word in words.split()
}  # fmt: skip
_UNITS = {
    "jour": "jour", "jours": "jour", "semaine": "semaine", "semaines": "semaine", "mois": "mois", "an": "an",
    "ans": "an", "annee": "an", "annees": "an", "heure": "heure", "heures": "heure", "euro": "euro",
    "euros": "euro", "€": "euro", "%": "%",
}  # fmt: skip

_TENS = frozenset({20, 30, 40, 50, 60})
_LINKS = frozenset({",", "ou", "et", "a", "(", ")", "-"})  # « 6 à 11 ans », « quinze (15) jours »
_TOKEN_RE = re.compile(r"\d{1,3}(?:[ .]\d{3})+(?!\d)|\d+(?:,\d+)?|[a-z]+|\S")


def fold(text: str) -> str:
    """Minuscules, sans accents ni marques de gras, espaces simples."""
    text = unicodedata.normalize("NFKD", text.lower().replace("pour cent", "%"))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[\s*_]+", " ", text)  # les marques de gras séparent parfois le nombre de son unité


def _words_value(words: list[int]) -> float:
    total = current = 0
    for value in words:
        if value == 1000:
            total, current = total + (current or 1) * 1000, 0
        elif value == 100:
            current = (current or 1) * 100
        elif value == 20 and current % 100 == 4:  # quatre-vingt
            current += 76
        else:
            current += value
    return float(total + current)


def extract_quantities(text: str) -> dict[tuple[float, str], str]:
    """(valeur, unité) → le texte lu. « un an » écrit en lettres compte comme 1.

    Lecture mot à mot, en une passe : le temps reste proportionnel à la longueur, même sur un texte piégé.
    """
    text = fold(text)
    found: dict[tuple[float, str], str] = {}
    numbers: list[tuple[float, str]] = []  # nombres lus depuis le dernier mot ordinaire, avec leur écriture
    words: list[int] = []  # nombre en lettres en cours de lecture
    start = end = 0

    def close_number() -> None:
        if words:
            numbers.append((_words_value(words), text[start:end]))
            words.clear()

    tokens = list(_TOKEN_RE.finditer(text))
    for index, match in enumerate(tokens):
        word = match.group()
        if word in _WORDS:
            if not words:
                start = match.start()
            words.append(_WORDS[word])
            end = match.end()
        elif word[0].isdecimal():  # comme \d : « ➀ » est un chiffre pour isdigit, pas pour float
            close_number()
            numbers.append((float(re.sub(r"[ .]", "", word).replace(",", ".")), word))
        elif word in _UNITS:
            close_number()
            for value, written in numbers:
                found.setdefault((value, _UNITS[word]), f"{written} {word}")
            numbers.clear()
        elif word == "et" and words and words[-1] in _TENS and _next_word(tokens, index) in {"un", "une", "onze"}:
            continue  # « soixante et onze » est un seul nombre, « vingt et trente » en font deux
        elif word in _LINKS:
            if word != "-":
                close_number()
        else:
            words.clear()
            numbers.clear()
    return found


def _next_word(tokens: list[re.Match[str]], index: int) -> str:
    return tokens[index + 1].group() if index + 1 < len(tokens) else ""
