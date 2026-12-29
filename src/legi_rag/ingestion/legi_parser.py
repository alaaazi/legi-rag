"""Lecture d'un article du fonds LEGI (LEGIARTI*.xml)."""

from __future__ import annotations

import datetime as dt

from lxml import etree

from legi_rag.domain.models import Article
from legi_rag.xml_text import clean, html_to_text, optional_text, parse_date, parse_xml


def _pick_valid(elements: list[etree._Element], today: dt.date) -> etree._Element | None:
    """Parmi plusieurs versions d'un titre (attributs debut / fin), celle valable aujourd'hui."""
    if not elements:
        return None
    for element in elements:
        start, end = parse_date(element.get("debut")), parse_date(element.get("fin"))
        if (start is None or start <= today) and (end is None or today < end):
            return element
    return max(elements, key=lambda e: e.get("debut") or "")


def _section_path(text: etree._Element, today: dt.date) -> tuple[str, ...]:
    path: list[str] = []
    level = text.find("TM")
    while level is not None:
        title = _pick_valid(level.findall("TITRE_TM"), today)
        if title is not None and (title.text or "").strip():
            path.append(clean(title.text or ""))
        level = level.find("TM")
    return tuple(path)


def parse_article(xml: bytes, today: dt.date | None = None) -> Article | None:
    """L'article, ou None si le fichier n'est pas un article LEGI."""
    today = today or dt.date.today()
    root = parse_xml(xml)
    if root is None or root.tag != "ARTICLE":
        return None
    article_id = optional_text(root, "META/META_COMMUN/ID") or ""
    if not article_id.startswith("LEGIARTI"):
        return None

    meta = root.find("META/META_SPEC/META_ARTICLE")
    text = root.find("CONTEXTE/TEXTE")
    text_id = text_title = text_nature = None
    section_path: tuple[str, ...] = ()
    if text is not None:
        text_id = text.get("cid") or None
        text_nature = (text.get("nature") or "").upper() or None
        title = _pick_valid(text.findall("TITRE_TXT"), today)
        if title is not None:
            text_title = clean(title.text or "") or title.get("c_titre_court")
        section_path = _section_path(text, today)

    return Article(
        id=article_id,
        num=optional_text(meta, "NUM"),
        state=(optional_text(meta, "ETAT") or "").upper(),
        start_date=parse_date(optional_text(meta, "DATE_DEBUT")),
        end_date=parse_date(optional_text(meta, "DATE_FIN")),
        text_id=text_id,
        text_title=text_title,
        text_nature=text_nature,
        section_path=section_path,
        content=html_to_text(root.find("BLOC_TEXTUEL/CONTENU")),
        note=html_to_text(root.find("NOTA/CONTENU")),
    )
