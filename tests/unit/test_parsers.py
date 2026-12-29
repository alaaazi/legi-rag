import datetime as dt
from pathlib import Path

from builders import decision_xml
from legi_rag.domain.models import Fund
from legi_rag.ingestion.chunking import chunk_document, split_text
from legi_rag.ingestion.juri_parser import parse_decision, strip_composition
from legi_rag.ingestion.legi_parser import parse_article
from legi_rag.xml_text import html_to_text, parse_xml

FIXTURES = Path(__file__).parents[1] / "fixtures"
TODAY = dt.date(2026, 12, 11)


def test_real_article() -> None:
    a = parse_article((FIXTURES / "LEGIARTI000032041571.xml").read_bytes(), TODAY)
    assert a is not None
    assert (a.num, a.state, a.is_kept) == ("1240", "VIGUEUR", True)
    assert (a.text_id, a.text_title) == ("LEGITEXT000006070721", "Code civil")
    assert (a.start_date, a.end_date) == (dt.date(2016, 10, 1), dt.date(2999, 1, 1))
    assert a.section_path[1] == "Titre III : Des sources d'obligations"  # le titre valable aujourd'hui
    assert a.content.startswith("Tout fait quelconque de l'homme")
    assert a.url == "https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032041571"
    [chunk] = chunk_document(a)
    assert chunk.content.startswith("Code civil\nLivre III")
    assert "\nArticle 1240\n" in chunk.content


def test_real_supreme_court_decision() -> None:
    d = parse_decision((FIXTURES / "JURITEXT000054392422.xml").read_bytes(), Fund.CASS)
    assert d is not None
    assert d.jurisdiction == "Cour de cassation"
    assert d.case_numbers == ("24-50.029",)
    assert (d.date, d.published, d.solution) == (dt.date(2026, 7, 3), True, "Annulation")
    assert "exequatur" in d.summary
    assert chunk_document(d)[0].content.startswith(d.title)
    assert "Sommaire : " in chunk_document(d)[0].content


def test_real_appeal_court_decision() -> None:
    d = parse_decision((FIXTURES / "JURITEXT000006949213.xml").read_bytes(), Fund.CAPP)
    assert d is not None
    assert d.jurisdiction == "Cour d'appel de Douai"
    assert d.content.startswith("FAITS ET PROCÉDURE")
    assert "PAR CES MOTIFS" in d.content
    assert "GREFFIER" not in d.content


def test_names_of_judges_clerks_and_lawyers_are_not_kept() -> None:
    body = (
        "Mme Présidente-Nom, présidente ; M. Greffier-Nom, greffier<br/>Faits et procédure<br/>Le salarié a saisi."
        "<br/>PAR CES MOTIFS, REJETTE<br/>LE GREFFIER, M. Greffier-Nom"
    )
    d = parse_decision(decision_xml("JURITEXT000000000001", "22-12345", body), Fund.CASS)
    assert d is not None
    assert "-Nom" not in repr(d)
    assert "PAR CES MOTIFS, REJETTE" in d.content


def test_full_text_is_indexed_only_without_a_real_summary() -> None:
    def contents(summary: str) -> str:
        d = parse_decision(decision_xml("JURITEXT000000000001", "22-12345", "Motifs.", summary=summary), Fund.CASS)
        assert d is not None
        return "".join(c.content for c in chunk_document(d))

    assert "Motifs." in contents("DÉTENTION PROVISOIRE")
    assert "Motifs." not in contents("Une règle énoncée en détail. " * 10)


def test_text_without_known_heading_is_kept_whole() -> None:
    assert strip_composition("Un texte sans intitulé connu.") == "Un texte sans intitulé connu."


def test_other_files_are_ignored() -> None:
    assert parse_article(b"<TEXTELR/>") is None
    assert parse_article(b"pas du xml") is None
    assert parse_decision(b"<ARTICLE/>", Fund.CASS) is None


def test_external_entities_are_not_resolved(tmp_path: Path) -> None:
    secret = tmp_path / "secret.txt"
    secret.write_text("SECRET")
    xml = f'<!DOCTYPE a [<!ENTITY x SYSTEM "{secret.as_uri()}">]><a>&x;</a>'.encode()
    assert "SECRET" not in html_to_text(parse_xml(xml))


def test_html_keeps_lines_and_tables() -> None:
    node = parse_xml("<C><p>Alinéa 1<br/>suite</p><table><tr><td>A</td><td>B</td></tr></table></C>".encode())
    assert html_to_text(node) == "Alinéa 1\nsuite\nA | B |"


def test_long_text_is_split_with_overlap_and_without_loss() -> None:
    body = "\n".join(f"Paragraphe {i} " + "x" * 300 for i in range(40))
    pieces = split_text(body, max_chars=2000, overlap=400)
    assert all(len(p) <= 2400 for p in pieces)
    assert pieces[0].split("\n")[-1] in pieces[1]
    assert all(f"Paragraphe {i} " in "".join(pieces) for i in range(40))
