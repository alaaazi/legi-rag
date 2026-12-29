"""Lecture des références juridiques dans un texte libre : articles de codes, lois, pourvois.

« les articles L. 1234-1 et L. 1234-5 du code du travail » → deux références rattachées au bon code.
Tout est déterministe : ni modèle d'IA, ni réseau.
"""

from __future__ import annotations

import re
import unicodedata
from bisect import bisect_left
from dataclasses import dataclass

from .codes import CATALOG, LegalText

_SUFFIX = r"(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies)"
_NUM = (
    r"(?:(?:L\.?\s?O|[LRDAlrd])\s?\.?\s?\*{0,2}\s?)?"  # partie législative ou réglementaire
    r"\d+(?:er)?(?:\s?[-–]\s?\d+)*"
    rf"(?:\s{_SUFFIX}\b)?"
    r"(?:\s(?![IVX]\b)[A-Z]\b(?!['’.]))?"  # « 1649 A », mais ni « L'… », ni « M. », ni « 63 I » (paragraphe I)
)
_PREFIXED_NUM = r"(?:L\.?\s?O|[LRD])\s?\.?\s?\*{0,2}\s?\d+(?:\s?[-–]\s?\d+)+(?:\s(?![IVX]\b)[A-Z]\b(?!['’.]))?"
_SEP = r"\s*(?:,\s*(?:et\s+|ou\s+)?|;\s*|\bet\b\s*|\bou\b\s*|\bà\b\s*)(?:l['’]article\s+|les\s+articles\s+)?"
_PINPOINT = (  # « 1er alinéa », « alinéa 2 », « , 3°, », « , II, »
    r"(?:\s*,?\s*(?:(?:alinéas?|al\.)\s*\d+(?:er)?|\d+(?:er|e|ème)?\s+alinéa|\d+°"
    r"|(?:premier|deuxième|second|troisième|dernier)\s+alinéa|(?-i:[IVX]{1,5})\b(?!['’]))\s*,?){0,4}"
)


def _alias_pattern(alias: str) -> str:
    escaped = re.escape(alias).replace(r"\ ", r"\s+").replace("'", "['’]")
    return escaped + (r"(?!\w)" if alias[-1].isalnum() else "")


def _law_aliases(text: LegalText) -> list[str]:
    names = [text.name, *text.aliases]
    if " n° " in text.name:
        names.append(text.name.replace(" n° ", " n°"))
        names.append(text.name.split(" du ")[0])  # « loi n° 89-462 »
    return names


_ALIASES: dict[str, LegalText] = {}
for _text in CATALOG:
    for _alias in _law_aliases(_text):
        _ALIASES[_alias.lower()] = _text


def _fold(value: str) -> str:
    """Minuscules, apostrophes droites, espaces simples : clé de comparaison des noms de codes."""
    return re.sub(r"\s+", " ", value.replace("’", "'")).strip().lower()


_CODE = "|".join(_alias_pattern(a) for a in sorted(_ALIASES, key=len, reverse=True))
_SAME = r"même\s+code|dudit\s+code|ce\s+code"  # renvoie au dernier code cité
_SELF = r"présent\s+code"  # renvoie au texte cité entre guillemets : indéterminable ici
_FOREIGN = (  # un autre texte, non reconnu : il ne faut surtout pas chercher l'article dans un code
    r"(?:code|loi|convention|contrat|décret|arrêté|règlement|traité|charte|constitution|directive|ordonnance"
    r"|accord|statuts?|bail|pacte|déclaration|protocole|annexe)\b"
    r"(?:(?!\s+et\s|\barticles?\b)[^,;.?!\n]){0,60}"
)
_LINK = r"\s*,?\s*(?:du\s+|de\s+la\s+|de\s+l['’]\s*|des\s+|de\s+|au\s+)?"
_OWNER = rf"(?:{_LINK}(?:(?P<code>{_CODE})|(?P<same>{_SAME})|(?P<self>{_SELF})|(?P<foreign>{_FOREIGN})))?"

_REFERENCE_RE = re.compile(
    rf"(?:"
    rf"\b(?i:articles|arts?\.)\s+(?P<many>{_NUM}(?:{_SEP}{_NUM})*)"
    rf"|\b(?i:article|art\.?)\s+(?P<one>{_NUM}(?:{_SEP}{_PREFIXED_NUM})*)"
    rf"|(?<![\w-])(?P<bare>{_PREFIXED_NUM}(?:{_SEP}{_PREFIXED_NUM})*)"
    rf"|(?<![\w-])(?P<short>\d+(?:-\d+)*)(?=\s+(?:du\s+)?(?i:{_CODE}))"  # « 700 du code de procédure civile »
    rf"){_PINPOINT}(?i:{_OWNER})"
)
_NUM_RE = re.compile(_NUM)
_CODE_MENTION_RE = re.compile(  # tout code nommé, reconnu ou non, avec ou sans numéro d'article
    rf"(?<!\w)(?i:(?P<known>{_CODE})"
    r"|(?P<other>(?<!même )(?<!dudit )(?<!ce )(?<!présent )code\s+"
    r"(?:électoral|minier|rural|(?:des|du|de\s+la|de|d['’]|de\s+l['’])\s*\w+)))"
)
_CASE_RE = re.compile(r"(?<![\d-])(\d{2})\s?-\s?(\d{2})\s?[.\s]?\s?(\d{3})(?![\d-])")


@dataclass(frozen=True, slots=True)
class ArticleReference:
    """Un article cité. `text` vaut None si le code n'est pas précisé ou pas reconnu."""

    num: str
    text: LegalText | None
    raw: str
    foreign_text: str | None = None
    deduced: bool = False  # le texte vient d'un « même code », pas d'un nom écrit à côté du numéro

    @property
    def key(self) -> str:
        return normalize_num(self.num)

    @property
    def label(self) -> str:
        owner = self.text.name if self.text else self.foreign_text
        return f"article {self.num}" + (f" — {owner}" if owner else "")


def normalize_num(num: str) -> str:
    """Clé de comparaison d'un numéro : « R.* 123-4 » → « r123-4 », « 1er » → « 1 ».

    La colonne générée `num_norm` applique la même règle en SQL ; un test vérifie qu'elles concordent.
    """
    key = re.sub(r"[\s.*]", "", num.replace("–", "-")).lower()
    return re.sub(r"^(\d+)er$", r"\1", key)


def _display(num: str) -> str:
    num = re.sub(r"\s+", " ", num.replace("–", "-")).strip()
    match = re.match(r"(?i)^(l\.?\s?o|[lrda])\s?\.?\s?(\*{0,2})\s?(\d.*)$", num)
    if not match:
        return re.sub(r"\s?-\s?", "-", num)
    prefix = re.sub(r"[.\s]", "", match.group(1)).upper()
    return prefix + match.group(2) + re.sub(r"\s?-\s?", "-", match.group(3))


def extract_article_references(text: str) -> list[ArticleReference]:
    """Toutes les références d'articles, dans l'ordre du texte, sans doublon."""
    # Espaces réduits à un seul : le motif reste linéaire, même sur un texte fait pour le ralentir.
    text = re.sub(r"\s+", " ", unicodedata.normalize("NFC", text))
    mentions = [m for m in _CODE_MENTION_RE.finditer(text) if not m["known"] or _is_code(m["known"])]
    starts = [m.start() for m in mentions]
    found: dict[tuple[str, str | None], ArticleReference] = {}
    for match in _REFERENCE_RE.finditer(text):
        owner: LegalText | None = None
        foreign: str | None = None
        if match["code"]:
            owner = _recognised(match["code"])
        elif match["same"] and (position := bisect_left(starts, match.start("same"))):
            antecedent = mentions[position - 1]
            owner, foreign = _recognised(antecedent["known"] or ""), antecedent["other"]
        elif match["foreign"]:
            foreign = match["foreign"].strip()
        numbers = match["many"] or match["one"] or match["bare"] or match["short"]
        for number in _NUM_RE.findall(numbers):
            reference = ArticleReference(
                _display(number), owner, match.group(0).strip(), foreign, deduced=bool(match["same"])
            )
            key = (reference.key, owner.id if owner else foreign)
            if key not in found or (found[key].deduced and not reference.deduced):
                found[key] = reference
    return list(found.values())


def _recognised(name: str) -> LegalText | None:
    return _ALIASES.get(_fold(name)) or _ALIASES.get(name.lower())


def _is_code(name: str) -> bool:
    text = _recognised(name)
    return text is not None and text.name.startswith("Code")


def extract_case_numbers(text: str) -> list[str]:
    """Numéros de pourvoi, au format « 19-12.345 »."""
    numbers = (f"{a}-{b}.{c}" for a, b, c in _CASE_RE.findall(text.replace("\xa0", " ")))
    return list(dict.fromkeys(numbers))
