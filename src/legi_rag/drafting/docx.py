"""Texte d'un document Word (.docx), lu directement dans l'archive ZIP.

Le fichier vient de l'extérieur : la lecture se fait en un seul passage, avec une taille maximale.
"""

from __future__ import annotations

import io
import zipfile
import zlib
from collections.abc import Iterator
from pathlib import Path
from typing import BinaryIO

from lxml import etree

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_PARAGRAPH, _TEXT = f"{_W}p", f"{_W}t"  # le texte supprimé en suivi des modifications est dans w:delText
_SEPARATORS = {f"{_W}tab": " ", f"{_W}br": " ", f"{_W}noBreakHyphen": "-"}
_OLD_VERSION_COPY = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
_PARTS = ("word/document.xml", "word/footnotes.xml", "word/endnotes.xml")
_MAX_XML_BYTES = 30_000_000  # total décompressé : garde-fou contre une archive piégée
MAX_TEXT_CHARS = 500_000


class UnreadableDocumentError(ValueError):
    """Le fichier n'est pas un document Word lisible."""


def _paragraphs(xml: bytes) -> Iterator[str]:
    """Paragraphes du document. Une zone de texte est un paragraphe dans un paragraphe : elle est lue une fois."""
    events = etree.iterparse(
        io.BytesIO(xml), events=("start", "end"), huge_tree=False, resolve_entities=False, no_network=True
    )
    opened: list[list[str]] = []
    copies = 0  # Word répète les zones de texte pour ses anciennes versions, dans mc:Fallback
    for event, node in events:
        if node.tag == _OLD_VERSION_COPY:
            copies += 1 if event == "start" else -1
        elif event == "start":
            if node.tag == _PARAGRAPH and not copies:
                opened.append([])
            continue
        elif node.tag == _PARAGRAPH and not copies:
            yield "".join(opened.pop())
        elif opened and not copies:
            opened[-1].append((node.text or "") if node.tag == _TEXT else _SEPARATORS.get(node.tag, ""))
        if event == "end":  # l'élément est lu : libérer la mémoire au fur et à mesure
            node.clear()
            if node.getprevious() is not None:
                del node.getparent()[0]


def read_docx(source: Path | BinaryIO) -> str:
    name = source.name if isinstance(source, Path) else "ce fichier"
    lines: list[str] = []
    length = 0
    try:
        with zipfile.ZipFile(source) as archive:
            parts = [archive.getinfo(part) for part in _PARTS if part in archive.namelist()]
            if not parts or parts[0].filename != _PARTS[0]:
                raise UnreadableDocumentError(f"{name} n'est pas un document Word (.docx)")
            budget = _MAX_XML_BYTES
            for part in parts:
                if part.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                    raise UnreadableDocumentError(f"{name} utilise une compression non prévue")
                with archive.open(part) as stream:  # lecture bornée : la taille annoncée peut être fausse
                    xml = stream.read(budget + 1)
                budget -= len(xml)
                if budget < 0:
                    raise UnreadableDocumentError(f"{name} est trop volumineux")
                for line in _paragraphs(xml):
                    length += len(line) + 1
                    if length > MAX_TEXT_CHARS:
                        raise UnreadableDocumentError(f"{name} dépasse {MAX_TEXT_CHARS} caractères")
                    lines.append(line)
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError, etree.XMLSyntaxError) as error:
        raise UnreadableDocumentError(f"{name} n'est pas un document Word (.docx) lisible") from error
    return "\n".join(lines)
