import datetime as dt
from pathlib import Path

import pytest

from builders import CIVIL, TRAVAIL, FakeEmbedder, article_path, article_xml, decision_xml, make_archive
from legi_rag.adapters.postgres import Pool, PostgresPassageRepository
from legi_rag.domain.models import Fund, SourceKind
from legi_rag.domain.references import normalize_num
from legi_rag.drafting.reference_check import ReferenceChecker, ReferenceStatus
from legi_rag.ingestion.pipeline import IngestionPipeline
from legi_rag.ingestion.scope import Scope
from legi_rag.retrieval.service import Retriever

NEXT_YEAR = (dt.date.today() + dt.timedelta(days=365)).isoformat()


@pytest.fixture
def retriever(
    pipeline: IngestionPipeline, repository: PostgresPassageRepository, embedder: FakeEmbedder, tmp_path: Path
) -> Retriever:
    rows = [
        (
            "L1234-1",
            "Lorsque le licenciement n'est pas motivé par une faute grave, le salarié a droit à un préavis.",
            {},
        ),
        ("L5221-2", "Le préfet délivre l'autorisation de travail au salarié étranger.", {}),
        ("L7777-7", "Règle sur le préavis à venir.", {"state": "VIGUEUR_DIFF", "start": NEXT_YEAR}),
        ("L6666-6", "Règle bientôt remplacée.", {"end": NEXT_YEAR}),
        ("L5555-5", "Le bizutage est interdit.", {"state": "ABROGE_DIFF", "end": NEXT_YEAR}),
        ("9", "Chacun a droit au respect de sa vie privée.", {"text_id": CIVIL, "title": "Code civil"}),
        ("9", "Disposition sans rapport.", {"text_id": TRAVAIL}),
        ("R*123-4", "Un décret en Conseil d'Etat.", {}),
        ("1er", "Premier article.", {"text_id": "JORFTEXT000000693454", "title": "Loi", "nature": "LOI"}),
    ]
    files = {}
    for i, (num, content, options) in enumerate(rows, 1):
        article_id = f"LEGIARTI{i:012d}"
        files[article_path(article_id)] = article_xml(article_id, num, content, **options)
    pipeline.apply(make_archive(tmp_path / "LEGI_20261202-210000.tar.gz", files), Fund.LEGI, Scope())
    decisions = {
        "juri/JURITEXT000000000001.xml": decision_xml(
            "JURITEXT000000000001", "22-12345", "Faits et procédure<br/>" + "Le salarié a saisi. " * 400,
            summary="La clause de non-concurrence sans contrepartie financière viole l'article 9 du code civil.",
        ),
        "juri/JURITEXT000000000002.xml": decision_xml(
            "JURITEXT000000000002", "20/01234", "Motifs sur le bail.", jurisdiction="Cour d'appel de Paris"
        ),
    }  # fmt: skip
    pipeline.apply(make_archive(tmp_path / "CASS_20261202-210000.tar.gz", decisions), Fund.CASS, Scope())
    return Retriever(repository, embedder)


def numbers(retriever: Retriever, question: str) -> list[str | None]:
    return [p.number for p in retriever.retrieve(question, decisions=0).passages]


def test_accents_do_not_matter(repository: PostgresPassageRepository, retriever: Retriever) -> None:
    assert repository.search_articles("prefet", None, 5)[0].number == "L5221-2"


def test_plain_question_works_without_embeddings(
    repository: PostgresPassageRepository, retriever: Retriever
) -> None:
    hits = repository.search_articles("Quel préavis dois-je respecter en cas de licenciement ?", None, 5)
    assert hits[0].number == "L1234-1"


def test_named_code_decides_between_equal_numbers(retriever: Retriever) -> None:
    first = retriever.retrieve("Que dit l'article 9 du code civil ?").passages[0]
    assert (first.title, first.number) == ("Code civil", "9")


def test_article_from_a_code_not_indexed_is_reported(retriever: Retriever) -> None:
    result = retriever.retrieve("Que dit l'article 9 du code pénal ?")
    assert result.missing_references == ["article 9 — Code pénal"]


def test_future_article_is_hidden(retriever: Retriever) -> None:
    assert "L7777-7" not in numbers(retriever, "article L7777-7 du code du travail, préavis à venir")


def test_article_whose_repeal_is_scheduled_still_applies(
    repository: PostgresPassageRepository, retriever: Retriever
) -> None:
    assert repository.search_articles("bizutage", None, 5)[0].number == "L5555-5"


def test_text_filter(retriever: Retriever) -> None:
    passages = retriever.retrieve("vie privée", decisions=0, text_ids=[CIVIL]).passages
    assert {p.text_id for p in passages} == {CIVIL}


def test_decisions_appear_once_and_can_be_filtered(retriever: Retriever) -> None:
    question = "clause de non-concurrence sans contrepartie financière"
    decisions = [p for p in retriever.retrieve(question).passages if p.kind is SourceKind.DECISION]
    assert [d.number for d in decisions].count("22-12.345") == 1
    assert decisions[0].number == "22-12.345"
    assert "Sommaire" in decisions[0].content

    paris = retriever.retrieve(question, articles=0, jurisdiction="Cour d'appel de Paris").passages
    assert [p.document_id for p in paris] == ["JURITEXT000000000002"]


def test_article_cited_by_the_closest_decision_comes_first(retriever: Retriever) -> None:
    result = retriever.retrieve("clause de non-concurrence", decisions=0).passages  # mots absents de l'article
    assert (result[0].title, result[0].number) == ("Code civil", "9")
    assert len({p.chunk_id for p in result}) == len(result)
    only_labour = retriever.retrieve("clause de non-concurrence", decisions=0, text_ids=[TRAVAIL]).passages
    assert {p.text_id for p in only_labour} == {TRAVAIL}


def test_decision_found_by_its_number(retriever: Retriever) -> None:
    assert (
        retriever.retrieve("Que dit le pourvoi n° 22-12.345 ?").passages[0].document_id == "JURITEXT000000000001"
    )


def test_python_and_sql_normalise_numbers_the_same_way(pool: Pool, retriever: Retriever) -> None:
    with pool.connection() as conn:
        rows = conn.execute("select num, num_norm from public.legi_chunks").fetchall()
    assert rows
    assert all(normalize_num(num) == key for num, key in rows)


def test_reference_checker(repository: PostgresPassageRepository, retriever: Retriever) -> None:
    draft = """Vu les articles L. 1234-1, L. 6666-6, L. 7777-7 et L. 4242-4 du code du travail ;
    Vu l'article 9 du code civil et l'article 121-3 du code pénal ; Vu l'article 1er de la loi du 5 juillet 1985 ;
    Vu l'article 6 de la Convention européenne ; Vu l'article 12 ; Soc., n° 22-12.345 ; Civ., n° 99-99.999"""
    checked = ReferenceChecker(repository).check(draft)
    assert checked[0].excerpt and checked[0].excerpt.startswith("Lorsque le licenciement")
    result = {r.reference: r.status for r in checked}
    assert result == {
        "article L1234-1 — Code du travail": ReferenceStatus.IN_FORCE,
        "article L6666-6 — Code du travail": ReferenceStatus.ENDING,
        "article L7777-7 — Code du travail": ReferenceStatus.FUTURE,
        "article L4242-4 — Code du travail": ReferenceStatus.NOT_FOUND,
        "article 9 — Code civil": ReferenceStatus.IN_FORCE,
        "article 121-3 — Code pénal": ReferenceStatus.TEXT_NOT_INDEXED,
        "article 1er — Loi n° 85-677 du 5 juillet 1985": ReferenceStatus.IN_FORCE,
        "article 6 — Convention européenne": ReferenceStatus.TEXT_NOT_INDEXED,
        "article 12": ReferenceStatus.TEXT_NOT_SPECIFIED,
        "n° 22-12.345": ReferenceStatus.KNOWN_DECISION,
        "n° 99-99.999": ReferenceStatus.UNKNOWN_DECISION,
    }


def test_a_deduced_code_is_never_enough_to_say_not_found(
    repository: PostgresPassageRepository, retriever: Retriever
) -> None:
    [_, deduced] = ReferenceChecker(repository).check("article 9 du code civil ; article L. 681-1 du même code")
    assert deduced.status is ReferenceStatus.TEXT_NOT_SPECIFIED
    assert deduced.detail and "Code civil" in deduced.detail
