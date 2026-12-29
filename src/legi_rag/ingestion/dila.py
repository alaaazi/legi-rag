"""Archives de la DILA : liste, téléchargement et lecture en streaming, sans extraction sur disque."""

from __future__ import annotations

import datetime as dt
import logging
import re
import tarfile
import time
from collections.abc import Collection, Iterator
from dataclasses import dataclass
from pathlib import Path

import httpx

from legi_rag.domain.models import Document, Fund
from legi_rag.domain.ports import ProviderError

from .juri_parser import parse_decision
from .legi_parser import parse_article

log = logging.getLogger(__name__)

BASE_URL = "https://echanges.dila.gouv.fr/OPENDATA/"
_MAX_FAILURES = 6  # essais d'affilée sans progrès
_ARCHIVE_RE = re.compile(
    r"(?:Freemium_(?P<global>[a-z]+)_global|(?P<increment>[A-Z]+))_(?P<stamp>\d{8}-\d{6})\.tar\.gz"
)


@dataclass(frozen=True, slots=True)
class Archive:
    name: str
    fund: Fund
    stamp: str  # AAAAMMJJ-HHMMSS : l'ordre alphabétique est l'ordre chronologique
    is_global: bool


@dataclass(frozen=True, slots=True)
class Upsert:
    document: Document


@dataclass(frozen=True, slots=True)
class Delete:
    document_id: str


Event = Upsert | Delete


def parse_archive_name(name: str) -> Archive | None:
    match = _ARCHIVE_RE.fullmatch(name)
    if not match:
        return None
    code = (match["global"] or match["increment"]).lower()
    if code not in {f.value for f in Fund}:
        return None
    return Archive(name, Fund(code), match["stamp"], match["global"] is not None)


def _is_final(error: httpx.HTTPError) -> bool:
    """Une erreur 404 ne se répare pas en réessayant ; une coupure ou une surcharge, si."""
    if not isinstance(error, httpx.HTTPStatusError):
        return False
    status = error.response.status_code
    return status < 500 and status not in (408, 416, 429)


class DilaClient:
    def __init__(self, base_url: str = BASE_URL, client: httpx.Client | None = None) -> None:
        self._base_url = base_url.rstrip("/") + "/"
        self._client = client or httpx.Client(
            timeout=60, follow_redirects=True, transport=httpx.HTTPTransport(retries=3)
        )

    def list_archives(self, fund: Fund) -> list[Archive]:
        """Archives publiées, de la plus ancienne à la plus récente.

        Une page en erreur ou vide lève une exception : sinon une panne de la DILA passerait pour
        « rien de nouveau aujourd'hui ».
        """
        url = f"{self._base_url}{fund.value.upper()}/"
        try:
            page = self._client.get(url).raise_for_status().text
        except httpx.HTTPError as error:
            raise ProviderError(f"DILA indisponible ({url}) : {error}") from error
        names = {match.group(0) for match in _ARCHIVE_RE.finditer(page)}
        archives = [a for a in map(parse_archive_name, names) if a and a.fund is fund]
        if not archives:
            raise ProviderError(f"aucune archive reconnue sur {url} : le format de la page a peut-être changé")
        return sorted(archives, key=lambda a: a.stamp)

    def download(self, archive: Archive, directory: Path) -> Path:
        """Télécharge l'archive ; le fichier final n'apparaît qu'une fois complet.

        Une coupure reprend là où le transfert s'est arrêté. L'abandon ne vient qu'après plusieurs essais
        d'affilée sans aucun octet reçu : une archive globale dépasse 1 Go.
        """
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / archive.name
        if path.exists():
            return path
        partial = path.with_name(path.name + ".part")
        url = f"{self._base_url}{archive.fund.value.upper()}/{archive.name}"
        failures = 0
        while True:
            received = partial.stat().st_size if partial.exists() else 0
            try:
                self._fetch(url, partial, received)
                return partial.replace(path)
            except httpx.HTTPError as error:
                progressed = partial.exists() and partial.stat().st_size > received
                failures = 0 if progressed else failures + 1
                if _is_final(error) or failures >= _MAX_FAILURES:
                    raise ProviderError(f"téléchargement interrompu ({archive.name}) : {error}") from error
                log.warning("téléchargement coupé (%s), reprise : %s", archive.name, type(error).__name__)
                time.sleep(min(2.0**failures, 30.0))

    def _fetch(self, url: str, partial: Path, received: int) -> None:
        headers = {"Accept-Encoding": "identity"} | ({"Range": f"bytes={received}-"} if received else {})
        with self._client.stream("GET", url, headers=headers) as response:
            if response.status_code == httpx.codes.REQUESTED_RANGE_NOT_SATISFIABLE:
                partial.unlink()  # reste d'un ancien essai qui ne correspond plus : repartir de zéro
            response.raise_for_status()
            resumed = response.status_code == httpx.codes.PARTIAL_CONTENT
            with partial.open("ab" if resumed else "wb") as file:
                for block in response.iter_raw():
                    file.write(block)


def read_archive(
    path: Path,
    fund: Fund,
    *,
    is_global: bool = False,
    text_ids: Collection[str] = (),
    today: dt.date | None = None,
) -> Iterator[Event]:
    """Événements de l'archive, dans l'ordre des fichiers, puis les suppressions listées par la DILA.

    Dans une archive globale, les textes hors vigueur ou hors de `text_ids` sont sautés sans être lus :
    l'identifiant du texte figure dans le chemin. Dans une incrémentale, tout est lu, car un article
    devenu « modifié » ou « abrogé » doit sortir de la base.
    """
    prefix = "JURITEXT" if fund.is_case_law else "LEGIARTI"
    file_re = re.compile(rf"{prefix}\d{{12}}\.xml$")
    id_re = re.compile(rf"{prefix}\d{{12}}")
    wanted = set(text_ids)
    deletions: list[str] = []
    with tarfile.open(path, mode="r|*") as tar:
        for member in tar:
            name = member.name
            is_deletion_list = name.endswith(f"liste_suppression_{fund.value}.dat")
            if not member.isfile() or not (is_deletion_list or file_re.search(name)):
                continue
            if is_global and ("non_vigueur" in name or (wanted and not wanted.intersection(name.split("/")))):
                continue
            file = tar.extractfile(member)
            if file is None:
                continue
            data = file.read()
            if is_deletion_list:
                deletions += id_re.findall(data.decode("utf-8", "replace"))
                continue
            document = parse_decision(data, fund) if fund.is_case_law else parse_article(data, today)
            if document is not None:
                yield Upsert(document) if document.is_kept else Delete(document.id)
    for document_id in deletions:
        yield Delete(document_id)
