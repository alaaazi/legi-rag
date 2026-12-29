"""Découpage des documents en extraits, chacun précédé de son contexte."""

from __future__ import annotations

from legi_rag.domain.models import Article, Chunk, Decision, Document

MAX_CHARS = 4000
OVERLAP = 400
MIN_SUMMARY_CHARS = 200  # en dessous, le « sommaire » n'est souvent qu'un titre


def _header(document: Document) -> str:
    if isinstance(document, Decision):
        lines = [document.title, f"Solution : {document.solution}" if document.solution else ""]
    else:
        lines = [
            document.text_title or document.text_id or "",
            " > ".join(document.section_path),
            f"Article {document.num}" if document.num else "Article",
        ]
    return "\n".join(line for line in lines if line)


def split_text(body: str, max_chars: int = MAX_CHARS, overlap: int = OVERLAP) -> list[str]:
    """Coupe entre les paragraphes, et reprend la fin du morceau précédent."""
    if len(body) <= max_chars:
        return [body]
    units: list[str] = []
    for paragraph in (p for p in body.split("\n") if p.strip()):
        rest = paragraph
        while len(rest) > max_chars:  # paragraphe plus long qu'un morceau : coupe franche
            units.append(rest[:max_chars])
            rest = rest[max_chars - overlap :]
        units.append(rest)

    pieces: list[str] = []
    current: list[str] = []
    size = 0
    for unit in units:
        if current and size + len(unit) + 1 > max_chars:
            pieces.append("\n".join(current))
            kept: list[str] = []
            kept_size = 0
            for previous in reversed(current):
                if kept_size + len(previous) > overlap:
                    break
                kept.insert(0, previous)
                kept_size += len(previous) + 1
            current, size = kept, kept_size
        current.append(unit)
        size += len(unit) + 1
    if current:
        pieces.append("\n".join(current))
    return pieces


def _bodies(document: Document, max_chars: int, overlap: int) -> list[str]:
    if isinstance(document, Article):
        body = f"{document.content}\n\nNota : {document.note}" if document.note else document.content
        return split_text(body, max_chars, overlap)
    # Un vrai sommaire énonce la règle dégagée par la décision : il est indexé seul. Le texte intégral, dix à
    # vingt fois plus long, reste accessible par son lien (ADR 0003).
    bodies = [f"Sommaire : {part}" for part in split_text(document.summary, max_chars, overlap) if part]
    if len(document.summary) >= MIN_SUMMARY_CHARS:
        return bodies
    return bodies + [part for part in split_text(document.content, max_chars, overlap) if part]


def chunk_document(document: Document, max_chars: int = MAX_CHARS, overlap: int = OVERLAP) -> list[Chunk]:
    header = _header(document)
    bodies = _bodies(document, max_chars, overlap)
    chunks = []
    for index, body in enumerate(bodies):
        part = f" (partie {index + 1}/{len(bodies)})" if len(bodies) > 1 else ""
        chunks.append(Chunk(document, index, f"{header}{part}\n\n{body}"))
    return chunks
