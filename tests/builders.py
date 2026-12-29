"""Fabriques de données de test au format de la DILA."""

from __future__ import annotations

import hashlib
import io
import math
import re
import tarfile
from collections.abc import Sequence
from pathlib import Path

from legi_rag.domain.models import Passage, SourceKind
from legi_rag.domain.ports import Completion

TRAVAIL = "LEGITEXT000006072050"
CIVIL = "LEGITEXT000006070721"


class FakeEmbedder:
    """Sac de mots haché : déterministe, sans modèle à télécharger."""

    name = "fake"

    def __init__(self) -> None:
        self.embedded: list[str] = []

    def embed_query(self, text: str) -> list[float]:
        vector = [0.0] * 1024
        for token in re.findall(r"\w+", text.lower()):
            vector[int(hashlib.sha256(token.encode()).hexdigest(), 16) % 1024] += 1.0
        norm = math.sqrt(sum(x * x for x in vector)) or 1.0
        return [x / norm for x in vector]

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        self.embedded += texts
        return [self.embed_query(t) for t in texts]


class ScriptedModel:
    """Modèle de langage qui rend des réponses écrites d'avance et retient ce qu'on lui a demandé."""

    name = "scripted"

    def __init__(self, *replies: str) -> None:
        self._replies = list(replies)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
        self.calls.append((system, user))
        return Completion(self._replies.pop(0), self.name)


def passage(
    num: str, content: str, *, title: str = "Code du travail", kind: SourceKind = SourceKind.ARTICLE
) -> Passage:
    return Passage(f"{num}#0", num, kind, title, num, content, f"https://example.test/{num}", None, 1.0, TRAVAIL)


def article_xml(
    article_id: str,
    num: str,
    content: str,
    *,
    state: str = "VIGUEUR",
    start: str = "2008-05-01",
    end: str = "2999-01-01",
    text_id: str = TRAVAIL,
    title: str = "Code du travail",
    nature: str = "CODE",
) -> bytes:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<ARTICLE><META><META_COMMUN><ID>{article_id}</ID></META_COMMUN><META_SPEC><META_ARTICLE>
<NUM>{num}</NUM><ETAT>{state}</ETAT><DATE_DEBUT>{start}</DATE_DEBUT><DATE_FIN>{end}</DATE_FIN>
</META_ARTICLE></META_SPEC></META>
<CONTEXTE><TEXTE cid="{text_id}" nature="{nature}">
<TITRE_TXT debut="1900-01-01" fin="2999-01-01">{title}</TITRE_TXT></TEXTE></CONTEXTE>
<BLOC_TEXTUEL><CONTENU><p>{content}</p></CONTENU></BLOC_TEXTUEL></ARTICLE>""".encode()


def decision_xml(
    decision_id: str,
    number: str,
    content: str,
    *,
    summary: str = "",
    jurisdiction: str = "Cour de cassation",
    date: str = "2024-03-05",
) -> bytes:
    title = f"{jurisdiction}, {date}, {number}"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<TEXTE_JURI_JUDI><META><META_COMMUN><ID>{decision_id}</ID></META_COMMUN><META_SPEC>
<META_JURI><TITRE>{title}</TITRE><DATE_DEC>{date}</DATE_DEC><JURIDICTION>{jurisdiction}</JURIDICTION>
<SOLUTION>Rejet</SOLUTION></META_JURI>
<META_JURI_JUDI><NUMEROS_AFFAIRES><NUMERO_AFFAIRE>{number}</NUMERO_AFFAIRE></NUMEROS_AFFAIRES>
<PUBLI_BULL publie="oui"/><FORMATION>CHAMBRE_SOCIALE</FORMATION>
<PRESIDENT>Mme Présidente-Nom</PRESIDENT><AVOCATS>Me Avocat-Nom</AVOCATS>
<RAPPORTEUR>M. Rapporteur-Nom</RAPPORTEUR></META_JURI_JUDI></META_SPEC></META>
<TEXTE><BLOC_TEXTUEL><CONTENU>{content}</CONTENU></BLOC_TEXTUEL>
<SOMMAIRE><ANA ID="1">{summary}</ANA></SOMMAIRE></TEXTE></TEXTE_JURI_JUDI>""".encode()


def article_path(article_id: str, *, text_id: str = TRAVAIL, in_force: bool = True) -> str:
    folder = "code_et_TNC_en_vigueur" if in_force else "code_et_TNC_non_vigueur"
    return f"legi/global/{folder}/LEGI/TEXT/{text_id}/article/LEGI/ARTI/{article_id}.xml"


def make_archive(path: Path, files: dict[str, bytes]) -> Path:
    with tarfile.open(path, "w:gz") as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path
