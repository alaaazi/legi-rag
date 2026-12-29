"""Lecture du XML : fichiers de la DILA et documents Word."""

from __future__ import annotations

import datetime as dt
import re

from lxml import etree

_BLOCK_TAGS = {"p", "div", "br", "tr", "li", "table", "ul", "ol", "h1", "h2", "h3", "h4", "blockquote"}


def parse_xml(xml: bytes) -> etree._Element | None:
    """Racine du document, ou None si le fichier est illisible. Entités et réseau désactivés."""
    parser = etree.XMLParser(recover=True, huge_tree=True, resolve_entities=False, no_network=True)
    try:
        return etree.fromstring(xml, parser=parser)
    except etree.XMLSyntaxError:
        return None


def parse_date(value: str | None) -> dt.date | None:
    if not value:
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def clean(text: str) -> str:
    text = re.sub(r"[ \t\r\f\v\xa0\u202f]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def optional_text(node: etree._Element | None, path: str) -> str | None:
    if node is None:
        return None
    return clean(node.findtext(path) or "") or None


def html_to_text(node: etree._Element | None) -> str:
    """Texte brut d'un bloc CONTENU, avec des retours à la ligne et des tableaux lisibles."""
    if node is None:
        return ""
    parts: list[str] = []

    def walk(element: etree._Element) -> None:
        tag = element.tag.lower() if isinstance(element.tag, str) else ""
        if tag == "br":
            parts.append("\n")
        if element.text and tag:  # tag vide : commentaire ou instruction XML
            parts.append(element.text)
        for child in element:
            walk(child)
            if child.tail:
                parts.append(child.tail)
        if tag in ("td", "th"):
            parts.append(" | ")
        elif tag in _BLOCK_TAGS and tag != "br":
            parts.append("\n")

    walk(node)
    return clean("".join(parts))
