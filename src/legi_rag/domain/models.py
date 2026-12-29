"""Objets métier échangés entre les couches."""

from __future__ import annotations

import datetime as dt
import hashlib
from dataclasses import dataclass, field
from enum import StrEnum

# ABROGE_DIFF : l'abrogation est votée mais pas encore effective, l'article s'applique toujours. C'est le cas de
# tout le code de procédure pénale actuel, remplacé au 1er janvier 2029. La recherche filtre ensuite sur les dates.
KEPT_STATES = frozenset({"VIGUEUR", "VIGUEUR_DIFF", "ABROGE_DIFF"})


class Fund(StrEnum):
    """Fonds documentaires publiés par la DILA."""

    LEGI = "legi"  # codes, lois et règlements consolidés
    CASS = "cass"  # Cour de cassation, arrêts publiés au bulletin
    INCA = "inca"  # Cour de cassation, arrêts inédits
    CAPP = "capp"  # cours d'appel et juridictions du premier degré

    @property
    def is_case_law(self) -> bool:
        return self is not Fund.LEGI


class SourceKind(StrEnum):
    ARTICLE = "article"
    DECISION = "decision"


@dataclass(frozen=True, slots=True)
class Article:
    """Une version d'un article de code ou de loi."""

    id: str
    num: str | None
    state: str
    start_date: dt.date | None
    end_date: dt.date | None
    text_id: str | None
    text_title: str | None
    text_nature: str | None
    section_path: tuple[str, ...] = ()
    content: str = ""
    note: str = ""

    @property
    def is_kept(self) -> bool:
        return self.state in KEPT_STATES and bool(self.content.strip())

    @property
    def url(self) -> str:
        kind = "codes" if (self.text_nature or "").upper() == "CODE" else "loda"
        return f"https://www.legifrance.gouv.fr/{kind}/article_lc/{self.id}"


@dataclass(frozen=True, slots=True)
class Decision:
    """Une décision de justice. Aucun nom de magistrat, de greffier ou d'avocat n'est conservé (ADR 0004)."""

    id: str
    fund: Fund
    title: str
    jurisdiction: str
    formation: str | None
    date: dt.date | None
    solution: str | None
    case_numbers: tuple[str, ...] = ()
    ecli: str | None = None
    published: bool = False
    summary: str = ""
    content: str = ""

    @property
    def is_kept(self) -> bool:
        return bool(self.summary.strip() or self.content.strip())

    @property
    def url(self) -> str:
        return f"https://www.legifrance.gouv.fr/juri/id/{self.id}"


Document = Article | Decision


@dataclass(frozen=True, slots=True)
class Chunk:
    """Un extrait indexé : le texte exact envoyé au modèle d'embedding."""

    document: Document
    index: int
    content: str

    @property
    def id(self) -> str:
        return f"{self.document.id}#{self.index}"

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.content.encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class Passage:
    """Un extrait renvoyé par la recherche."""

    chunk_id: str
    document_id: str
    kind: SourceKind
    title: str
    number: str | None
    content: str
    url: str
    date: dt.date | None
    score: float
    text_id: str | None = None

    @property
    def label(self) -> str:
        if self.kind is SourceKind.ARTICLE and self.number:
            return f"{self.title}, article {self.number}"
        return self.title


@dataclass(frozen=True, slots=True)
class RetrievalResult:
    passages: list[Passage] = field(default_factory=list)
    # références citées dans la question mais absentes de la base
    missing_references: list[str] = field(default_factory=list)
