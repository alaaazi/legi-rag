"""Lecture d'une décision de justice (JURITEXT*.xml, fonds CASS, INCA et CAPP).

Les champs PRESIDENT, RAPPORTEUR, AVOCAT_GL et AVOCATS ne sont volontairement jamais lus, et l'en-tête
de l'arrêt (composition de la juridiction) est retiré quand il est reconnaissable : voir l'ADR 0004.
"""

from __future__ import annotations

import re

from legi_rag.domain.models import Decision, Fund
from legi_rag.xml_text import clean, html_to_text, optional_text, parse_date, parse_xml

_BODY_START_RE = re.compile(
    r"^\W*(?:\d+[°.)]?\s*)?(?:FAITS?\b.{0,30}PROC[ÉE]DURE|EXPOS[ÉE]\s+D(?:U\s+LITIGE|ES\s+FAITS)|FAITS\b"
    r"|RAPPEL\s+DES\s+FAITS|SUR\s+(?:LE|LES|L['’]\w+)\s+(?:\w+\s+){0,3}MOYENS?|ATTENDU|VU\s+(?:L['’]|LES?\s)ARTICLE)",
    re.IGNORECASE | re.MULTILINE,
)
_SIGNATURE_RE = re.compile(  # « LE GREFFIER » en capitales, même collé au texte, ou en début de ligne
    r"\b(?:LE|LA)\s+(?:GREFFI[EÈ]RE?|PR[ÉE]SIDENTE?)\b"
    r"|(?m:^)\W*(?i:(?:le|la)\s+(?:greffi[eè]re?|pr[ée]sidente?))\s*(?:[,:]|$)"
)
_SIGNATURE_WINDOW = 700


def strip_composition(text: str) -> str:
    """Retire l'en-tête (parties, composition, avocats) et le bloc de signatures, s'ils sont identifiés."""
    start = _BODY_START_RE.search(text)
    if start and start.start() <= max(len(text) * 0.6, 3000):
        text = text[start.start() :].lstrip()
    tail_from = max(len(text) - _SIGNATURE_WINDOW, 0)
    signature = _SIGNATURE_RE.search(text, tail_from)
    return text[: signature.start()].rstrip() if signature else text


def _case_number(raw: str) -> str:
    """« 24-50029 » → « 24-50.029 », la forme écrite dans les décisions."""
    return re.sub(r"^(\d{2})-(\d{2})\.?(\d{3})$", r"\1-\2.\3", raw.strip())


def parse_decision(xml: bytes, fund: Fund) -> Decision | None:
    """La décision, ou None si le fichier n'est pas une décision judiciaire."""
    root = parse_xml(xml)
    if root is None or root.tag != "TEXTE_JURI_JUDI":
        return None
    decision_id = optional_text(root, "META/META_COMMUN/ID") or ""
    if not decision_id.startswith("JURITEXT"):
        return None

    common = root.find("META/META_SPEC/META_JURI")
    judicial = root.find("META/META_SPEC/META_JURI_JUDI")
    numbers = [e.text or "" for e in root.iterfind(".//NUMEROS_AFFAIRES/NUMERO_AFFAIRE")]
    bulletin = judicial.find("PUBLI_BULL") if judicial is not None else None

    summaries: list[str] = []
    for node in root.iterfind("TEXTE/SOMMAIRE/*"):
        text = clean(" ".join(str(part) for part in node.itertext())).strip(" .\n")
        if text and node.get("TYPE") != "REFERENCE" and text not in summaries:
            summaries.append(text)

    return Decision(
        id=decision_id,
        fund=fund,
        title=optional_text(common, "TITRE") or decision_id,
        jurisdiction=optional_text(common, "JURIDICTION") or "",
        formation=optional_text(judicial, "FORMATION"),
        date=parse_date(optional_text(common, "DATE_DEC")),
        solution=optional_text(common, "SOLUTION"),
        case_numbers=tuple(dict.fromkeys(_case_number(n) for n in numbers if n.strip())),
        ecli=optional_text(judicial, "ECLI"),
        published=bulletin is not None and bulletin.get("publie") == "oui",
        summary="\n".join(summaries),
        content=strip_composition(html_to_text(root.find("TEXTE/BLOC_TEXTUEL/CONTENU"))),
    )
