"""Périmètre indexé : quels textes et quelles décisions garder."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Self

from legi_rag.domain.codes import JUDICIAL_SCOPE
from legi_rag.domain.models import Article, Document


@dataclass(frozen=True, slots=True)
class Scope:
    """Sans critère, tout est gardé."""

    text_ids: frozenset[str] = frozenset()
    codes_only: bool = False
    decided_since: dt.date | None = None
    published_only: bool = False
    jurisdictions: frozenset[str] = frozenset()

    @classmethod
    def judicial(
        cls, *, decided_since: dt.date | None = None, jurisdictions: frozenset[str] = frozenset()
    ) -> Self:
        """Les textes utiles au quotidien dans une juridiction judiciaire."""
        return cls(
            text_ids=frozenset(t.id for t in JUDICIAL_SCOPE),
            decided_since=decided_since,
            jurisdictions=jurisdictions,
        )

    def accepts(self, document: Document) -> bool:
        if isinstance(document, Article):
            in_texts = not self.text_ids or document.text_id in self.text_ids
            return in_texts and (not self.codes_only or document.text_nature == "CODE")
        if self.published_only and not document.published:
            return False
        if self.decided_since and (document.date is None or document.date < self.decided_since):
            return False
        return not self.jurisdictions or document.jurisdiction in self.jurisdictions
