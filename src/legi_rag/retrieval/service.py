"""Recherche des sources, en trois temps.

1. Les références écrites dans la question sont lues par du code et placées en tête.
2. La base classe les articles et les décisions proches de la question (sens et mots).
   Avec un reformulateur (rewriting.py), la question est aussi cherchée dans les mots de la loi.
3. Les articles que citent les décisions les plus proches remontent : un juge a déjà fait le lien entre les
   mots d'une affaire (« clause pénale ») et l'article applicable, qui souvent ne les emploie pas.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import replace

from legi_rag.domain.models import Passage, RetrievalResult
from legi_rag.domain.ports import Embedder, PassageRepository, ProviderError, Vector
from legi_rag.domain.references import extract_article_references, extract_case_numbers

from .rewriting import QuestionRewriter, Rewriting

log = logging.getLogger(__name__)

# Réglés sur la moitié « réglage » des questions, voir docs/evaluation.md
CANDIDATES = 30
CITING_DECISIONS = 15
CITED_ARTICLES = 12
CITATION_WEIGHT = 0.7
TERMS_WEIGHT = 1.0  # la question reformulée, à côté de la question posée (1.0)
PROPOSED_WEIGHT = 1.0  # les articles proposés par le modèle, s'ils existent dans la base
RRF_K = 20  # même constante que dans la fonction SQL : les scores s'additionnent


def _merge(results: Iterable[tuple[Sequence[Passage], float]]) -> list[Passage]:
    """Additionne les scores pondérés d'une même source trouvée par plusieurs recherches."""
    merged: dict[str, Passage] = {}
    for passages, weight in results:
        for passage in passages:
            known = merged.get(passage.chunk_id)
            score = weight * passage.score + (known.score if known else 0.0)
            merged[passage.chunk_id] = replace(passage, score=score)
    return sorted(merged.values(), key=lambda p: -p.score)


class Retriever:
    def __init__(
        self, repository: PassageRepository, embedder: Embedder, rewriter: QuestionRewriter | None = None
    ) -> None:
        self._repository = repository
        self._embedder = embedder
        self._rewriter = rewriter

    def retrieve(
        self,
        question: str,
        *,
        articles: int = 8,
        decisions: int = 4,
        text_ids: Sequence[str] | None = None,
        jurisdiction: str | None = None,
    ) -> RetrievalResult:
        exact, missing = self._explicit_references(question)
        rewriting = self._rewriter.rewrite(question) if self._rewriter else Rewriting()
        queries = [(question, self._embed(question), 1.0)]
        if rewriting.terms:
            queries.append((rewriting.terms, self._embed(rewriting.terms), TERMS_WEIGHT))
        rulings = _merge(
            (self._repository.search_decisions(text, vector, CITING_DECISIONS, jurisdiction), weight)
            for text, vector, weight in queries
        )[:CITING_DECISIONS]
        found: list[Passage] = []
        if articles:
            candidates = _merge(
                (self._repository.search_articles(text, vector, CANDIDATES, text_ids), weight)
                for text, vector, weight in queries
            )
            proposed = [
                (r.key, r.text.id)
                for r in rewriting.articles
                if r.text and (not text_ids or r.text.id in text_ids)
            ]
            ranked = self._promote(candidates, self._most_cited(rulings, text_ids), CITATION_WEIGHT)
            found = self._promote(ranked, proposed, PROPOSED_WEIGHT)[:articles]
        unique: dict[str, Passage] = {}
        # Un article demandé par son numéro garde la première place
        for passage in (*exact, *found, *rulings[:decisions]):
            unique.setdefault(passage.chunk_id, passage)
        return RetrievalResult(list(unique.values()), missing)

    @staticmethod
    def _most_cited(rulings: Sequence[Passage], text_ids: Sequence[str] | None) -> list[tuple[str, str]]:
        """Articles les plus cités par les décisions, les plus proches de la question comptant davantage."""
        votes: defaultdict[tuple[str, str], float] = defaultdict(float)
        for rank, ruling in enumerate(rulings, 1):
            for reference in extract_article_references(ruling.content):
                if reference.text and (not text_ids or reference.text.id in text_ids):
                    votes[reference.key, reference.text.id] += 1 / (5 + rank)
        return sorted(votes, key=lambda key: (-votes[key], key))[:CITED_ARTICLES]

    def _promote(
        self, candidates: Sequence[Passage], references: Sequence[tuple[str, str]], weight: float
    ) -> list[Passage]:
        """Augmente le score des articles désignés par leur numéro. Ceux que la base n'a pas sont ignorés."""
        existing = self._repository.cited_articles(references)
        ranked = {p.chunk_id: p for p in candidates}
        for rank, key in enumerate((k for k in references if k in existing), 1):
            passage = ranked.get(existing[key].chunk_id, existing[key])
            score = passage.score + weight / (RRF_K + rank)
            ranked[passage.chunk_id] = replace(passage, score=score)
        return sorted(ranked.values(), key=lambda p: -p.score)  # tri stable : à égalité, ordre de la base

    def _embed(self, question: str) -> Vector | None:
        """Sans embedding (panne du fournisseur), la recherche plein texte répond seule."""
        try:
            return self._embedder.embed_query(question)
        except ProviderError as error:
            log.warning("recherche dégradée, plein texte seul : %s", error)
            return None

    def _explicit_references(self, question: str) -> tuple[list[Passage], list[str]]:
        found: list[Passage] = []
        missing: list[str] = []
        for reference in extract_article_references(question):
            matches = (
                []
                if reference.foreign_text
                else self._repository.find_articles(
                    reference.key,
                    reference.text.id if reference.text else None,
                    limit=1 if reference.text else 3,
                )
            )
            found += [m.passage for m in matches]
            if not matches:
                missing.append(reference.label)
        for number in extract_case_numbers(question):
            decision = self._repository.find_decision(number)
            if decision:
                found.append(decision)
            else:
                missing.append(f"pourvoi n° {number}")
        return found, missing
