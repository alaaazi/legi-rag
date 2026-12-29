"""Application d'une archive à la base : idempotente, reprenable, économe en embeddings."""

from __future__ import annotations

import datetime as dt
import logging
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from legi_rag.domain.models import Chunk, Document, Fund
from legi_rag.domain.ports import Embedder, Vector

from .chunking import chunk_document
from .dila import Archive, DilaClient, Upsert, parse_archive_name, read_archive
from .scope import Scope

log = logging.getLogger(__name__)
BATCH_SIZE = 128


class IndexStore(Protocol):
    def bind_embedding_model(self, name: str) -> None: ...
    def applied_archives(self, fund: Fund) -> list[Archive]: ...
    def mark_applied(self, name: str, fund: Fund, *, is_global: bool, upserted: int, deleted: int) -> None: ...
    def content_hashes(self, fund: Fund, chunk_ids: Sequence[str]) -> dict[str, str]: ...
    def save(
        self, fund: Fund, chunks: Sequence[Chunk], vectors: dict[str, Vector], deleted: Collection[str]
    ) -> int: ...
    def now(self) -> dt.datetime: ...
    def prune(self, fund: Fund, not_seen_since: dt.datetime) -> int: ...


@dataclass(slots=True)
class ArchiveReport:
    archive: str
    upserted: int = 0
    deleted: int = 0
    embedded_chunks: int = 0
    skipped: bool = False


class IngestionPipeline:
    def __init__(self, store: IndexStore, embedder: Embedder, batch_size: int = BATCH_SIZE) -> None:
        self._store = store
        self._embedder = embedder
        self._batch_size = batch_size

    def apply(
        self, path: Path, fund: Fund, scope: Scope, *, force: bool = False, today: dt.date | None = None
    ) -> ArchiveReport:
        """Applique une archive. En cas d'arrêt, relancer reprend sans recalculer les embeddings acquis."""
        report = ArchiveReport(path.name)
        archive = parse_archive_name(path.name)
        is_global = archive is not None and archive.is_global
        if not force and any(a.name == path.name for a in self._store.applied_archives(fund)):
            report.skipped = True
            return report
        self._store.bind_embedding_model(self._embedder.name)
        started_at = self._store.now()

        pending: dict[str, Document] = {}
        deleted: set[str] = set()
        for event in read_archive(path, fund, is_global=is_global, text_ids=scope.text_ids, today=today):
            if isinstance(event, Upsert) and scope.accepts(event.document):
                deleted.discard(event.document.id)
                pending[event.document.id] = event.document
            else:  # supprimé, plus en vigueur, ou sorti du périmètre
                document_id = event.document.id if isinstance(event, Upsert) else event.document_id
                pending.pop(document_id, None)
                deleted.add(document_id)
            if len(pending) >= self._batch_size or len(deleted) >= 5000:
                self._flush(fund, pending, deleted, report)
        self._flush(fund, pending, deleted, report)
        if is_global:  # l'archive globale fait foi : ce qu'elle ne contient plus est retiré
            report.deleted += self._store.prune(fund, started_at)
        self._store.mark_applied(
            path.name, fund, is_global=is_global, upserted=report.upserted, deleted=report.deleted
        )
        log.info("archive appliquée : %s", report)
        return report

    def _flush(self, fund: Fund, pending: dict[str, Document], deleted: set[str], report: ArchiveReport) -> None:
        chunks = [chunk for document in pending.values() for chunk in chunk_document(document)]
        known = self._store.content_hashes(fund, [c.id for c in chunks]) if chunks else {}
        changed = [c for c in chunks if known.get(c.id) != c.content_hash]
        embeddings = self._embedder.embed_documents([c.content for c in changed]) if changed else []
        vectors = {c.id: v for c, v in zip(changed, embeddings, strict=True)}
        report.deleted += self._store.save(fund, chunks, vectors, deleted)
        report.upserted += len(pending)
        report.embedded_chunks += len(changed)
        log.info("%s : %d documents, %d embeddings calculés", fund.value, report.upserted, report.embedded_chunks)
        pending.clear()
        deleted.clear()


class SyncService:
    """Premier chargement et mise à jour quotidienne depuis le site de la DILA."""

    def __init__(self, store: IndexStore, pipeline: IngestionPipeline, client: DilaClient, data_dir: Path) -> None:
        self._store = store
        self._pipeline = pipeline
        self._client = client
        self._data_dir = data_dir

    def initialise(self, fund: Fund, scope: Scope, *, keep: bool = False) -> list[ArchiveReport]:
        globals_ = [a for a in self._client.list_archives(fund) if a.is_global]
        if not globals_:
            raise RuntimeError(f"aucune archive globale publiée pour {fund.value}")
        return [self._run(globals_[-1], scope, keep), *self.update(fund, scope, keep=keep)]

    def update(self, fund: Fund, scope: Scope, *, keep: bool = False) -> list[ArchiveReport]:
        applied = self._store.applied_archives(fund)
        bases = [a.stamp for a in applied if a.is_global]
        if not bases:
            raise RuntimeError(f"fonds {fund.value} jamais chargé : lancez d'abord « legi-rag ingest init »")
        done = {a.name for a in applied}
        todo = [
            a
            for a in self._client.list_archives(fund)
            if not a.is_global and a.stamp > max(bases) and a.name not in done
        ]
        return [self._run(archive, scope, keep) for archive in todo]

    def _run(self, archive: Archive, scope: Scope, keep: bool) -> ArchiveReport:
        path = self._client.download(archive, self._data_dir)
        report = self._pipeline.apply(path, archive.fund, scope)
        if not keep:
            path.unlink(missing_ok=True)
        return report
