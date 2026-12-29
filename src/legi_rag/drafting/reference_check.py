"""Contrôle des références d'un projet de décision : chaque article visé existe-t-il, est-il en vigueur ?"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from legi_rag.domain.models import Passage
from legi_rag.domain.ports import PassageRepository
from legi_rag.domain.references import ArticleReference, extract_article_references, extract_case_numbers


class ReferenceStatus(StrEnum):
    IN_FORCE = "en_vigueur"
    ENDING = "fin_programmee"  # en vigueur, mais une date de fin est déjà publiée
    FUTURE = "entree_en_vigueur_differee"
    NOT_FOUND = "introuvable"  # abrogé, déplacé, ou numéro erroné
    TEXT_NOT_SPECIFIED = "texte_non_precise"
    TEXT_NOT_INDEXED = "texte_non_indexe"  # la base ne permet pas de conclure
    KNOWN_DECISION = "decision_trouvee"
    UNKNOWN_DECISION = "decision_absente_de_la_base"


EXCERPT_CHARS = 140
TO_REVIEW = frozenset(
    {
        ReferenceStatus.ENDING,
        ReferenceStatus.FUTURE,
        ReferenceStatus.NOT_FOUND,
        ReferenceStatus.TEXT_NOT_SPECIFIED,
    }
)


@dataclass(frozen=True, slots=True)
class CheckedReference:
    reference: str
    status: ReferenceStatus
    found_in: str  # le passage du projet
    url: str | None = None
    detail: str | None = None
    excerpt: str | None = None  # début du texte actuel : un numéro peut avoir été réattribué

    @property
    def needs_review(self) -> bool:
        return self.status in TO_REVIEW


def _excerpt(passage: Passage) -> str:
    """Premiers mots de l'article, sans l'en-tête de contexte ajouté à l'indexation."""
    body = " ".join(passage.content.split("\n\n", 1)[-1].split())
    return body if len(body) <= EXCERPT_CHARS else body[:EXCERPT_CHARS].rsplit(" ", 1)[0] + " …"


class ReferenceChecker:
    def __init__(self, repository: PassageRepository) -> None:
        self._repository = repository

    def check(self, text: str) -> list[CheckedReference]:
        indexed = self._repository.indexed_text_ids()
        articles = [self._check_article(r, indexed) for r in extract_article_references(text)]
        return articles + [self._check_decision(n) for n in extract_case_numbers(text)]

    def _check_article(self, reference: ArticleReference, indexed: set[str]) -> CheckedReference:
        def result(
            status: ReferenceStatus, passage: Passage | None = None, detail: str | None = None
        ) -> CheckedReference:
            url, excerpt = (passage.url, _excerpt(passage)) if passage else (None, None)
            return CheckedReference(reference.label, status, reference.raw, url, detail, excerpt)

        if reference.text is None:
            if reference.foreign_text:
                return result(ReferenceStatus.TEXT_NOT_INDEXED)
            return result(ReferenceStatus.TEXT_NOT_SPECIFIED)
        if reference.text.id not in indexed:
            return result(ReferenceStatus.TEXT_NOT_INDEXED)
        matches = self._repository.find_articles(reference.key, reference.text.id, limit=1, include_future=True)
        if not matches and reference.deduced:  # une déduction ne suffit pas pour dire « introuvable »
            detail = f"« même code » compris comme « {reference.text.name} », où ce numéro n'existe pas"
            return result(ReferenceStatus.TEXT_NOT_SPECIFIED, detail=detail)
        if not matches:
            return result(ReferenceStatus.NOT_FOUND, detail="abrogé, déplacé ou numéro erroné")
        match = matches[0]
        if not match.in_force:
            return result(ReferenceStatus.FUTURE, match.passage, f"à compter du {match.passage.date}")
        if match.end_date:
            return result(ReferenceStatus.ENDING, match.passage, f"jusqu'au {match.end_date}")
        return result(ReferenceStatus.IN_FORCE, match.passage)

    def _check_decision(self, number: str) -> CheckedReference:
        decision = self._repository.find_decision(number)
        label = f"n° {number}"
        if decision is None:
            return CheckedReference(label, ReferenceStatus.UNKNOWN_DECISION, label)
        return CheckedReference(label, ReferenceStatus.KNOWN_DECISION, label, decision.url, decision.title)
