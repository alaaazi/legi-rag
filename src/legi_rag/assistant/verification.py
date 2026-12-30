"""Contrôles appliqués à chaque réponse. Du code, pas un modèle : le même texte donne le même verdict."""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from collections.abc import Sequence

from legi_rag.domain.models import Passage
from legi_rag.domain.references import extract_article_references, extract_case_numbers, normalize_num

from .dates import PartialDate, extract_dates, is_supported
from .quantities import extract_quantities

_CITATION_RE = re.compile(r"\[(\d{1,2}(?:\s*[,;]\s*\d{1,2})*)\]")
_QUOTE_RE = re.compile(r"«\s*([^«»]{25,}?)\s*»")


def cited_numbers(text: str) -> list[int]:
    numbers = (int(n) for group in _CITATION_RE.findall(text) for n in re.findall(r"\d+", group))
    return sorted(set(numbers))


def _flat(text: str) -> str:
    """Texte réduit à ses mots : la ponctuation et la casse ne comptent pas dans une comparaison."""
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join(re.findall(r"\w+", text))


def _known_articles(passages: Sequence[Passage]) -> dict[str, set[str | None]]:
    """Numéro → textes où les sources le situent (None : la source ne le dit pas)."""
    known: defaultdict[str, set[str | None]] = defaultdict(set)
    for passage in passages:
        if passage.number:
            known[normalize_num(passage.number)].add(passage.text_id)
        for reference in extract_article_references(passage.content):
            # Dans un code, « l'article 12 » sans autre précision renvoie au même code.
            unnamed = None if reference.foreign_text else passage.text_id
            known[reference.key].add(reference.text.id if reference.text else unnamed)
    return known


def _known_dates(passages: Sequence[Passage], question: str) -> set[PartialDate]:
    """Dates des sources et de la question. Pas celle du jour : un modèle peut la donner comme échéance."""
    known = {PartialDate.of(p.date) for p in passages if p.date}
    return known.union(
        *(extract_dates(t) for p in passages for t in (p.content, p.label)), extract_dates(question)
    )


def find_problems(text: str, passages: Sequence[Passage], question: str = "") -> list[str]:
    """Ce qui empêche d'afficher la réponse. Liste vide : tout ce qui est contrôlable est vérifié."""
    problems: list[str] = []
    cited = cited_numbers(text)
    if not cited:
        problems.append("aucune source n'est citée au format [n]")
    problems += [f"la source [{n}] n'existe pas" for n in cited if not 1 <= n <= len(passages)]

    corpus = "\n".join(p.content for p in passages)
    known_articles = _known_articles(passages)
    known_cases = {p.number for p in passages if p.number} | set(extract_case_numbers(corpus))
    body = _CITATION_RE.sub(" ", text)
    problems += [
        f"l'{r.label} est cité mais ne figure dans aucune source"
        for r in extract_article_references(body)
        if r.key not in known_articles or (r.text and not known_articles[r.key] & {r.text.id, None})
    ]
    problems += [
        f"le pourvoi n° {n} est cité mais ne figure dans aucune source"
        for n in extract_case_numbers(body)
        if n not in known_cases
    ]

    known_quantities = extract_quantities(f"{corpus}\n{question}").keys()
    problems += [
        f"« {written} » ne figure dans aucune source"
        for quantity, written in extract_quantities(body).items()
        if quantity not in known_quantities
    ]
    known_dates = _known_dates(passages, question)
    problems += [
        f"la date « {date.label} » ne figure ni dans les sources ni dans la question : "
        "donne le délai et son point de départ, sans calculer de date"
        for date in sorted(extract_dates(body), key=str)
        if not is_supported(date, known_dates)
    ]
    if "<source" in text:
        problems.append("la réponse recopie les balises des sources au lieu de rédiger")

    flat_corpus = _flat(corpus)
    for quote in _QUOTE_RE.findall(body):
        fragments = [_flat(f) for f in re.split(r"\(?\[?(?:…|\.\.\.)\]?\)?", quote)]
        if any(f and f not in flat_corpus for f in fragments):
            problems.append(f"la citation « {quote[:60]}… » n'est pas recopiée mot pour mot")
    return problems
