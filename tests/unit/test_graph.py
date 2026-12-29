from collections.abc import Sequence

from builders import FakeEmbedder, ScriptedModel, passage
from legi_rag.adapters.tracing import NullTracer
from legi_rag.assistant.graph import LegalAssistant, parse_selection
from legi_rag.assistant.models import AnswerStatus, Audience
from legi_rag.domain.models import Fund, Passage
from legi_rag.domain.ports import ArticleMatch, ProviderError, Vector
from legi_rag.retrieval.service import Retriever


class FakeRepository:
    def __init__(self, *passages: Passage) -> None:
        self.passages = list(passages)
        self.vectors: list[Vector | None] = []

    def find_articles(
        self, key: str, text_id: str | None, *, limit: int = 3, include_future: bool = False
    ) -> list[ArticleMatch]:
        return [ArticleMatch(p, True, None) for p in self.passages if (p.number or "").lower() == key][:limit]

    def cited_articles(self, references: Sequence[tuple[str, str]]) -> dict[tuple[str, str], Passage]:
        return {}

    def search_articles(
        self, query: str, vector: Vector | None, k: int, text_ids: Sequence[str] | None = None
    ) -> list[Passage]:
        self.vectors.append(vector)
        return self.passages[:k]

    def search_decisions(
        self, query: str, vector: Vector | None, k: int, jurisdiction: str | None = None
    ) -> list[Passage]:
        return []

    def find_decision(self, case_number: str) -> Passage | None:
        return None

    def indexed_text_ids(self) -> set[str]:
        return set()

    def indexed_funds(self) -> set[Fund]:
        return set()


NOTICE = passage("L1234-1", "Le salarié a droit à un préavis d'un mois.")
OTHER = passage("L3141-3", "Le salarié a droit à un congé de deux jours et demi.")


def assistant(model: ScriptedModel, *passages: Passage) -> LegalAssistant:
    return LegalAssistant(Retriever(FakeRepository(*passages), FakeEmbedder()), model, NullTracer())


def test_answer_lists_only_the_sources_it_cites() -> None:
    model = ScriptedModel('{"pertinentes": [2]}', "Un mois de préavis [1].")
    answer = assistant(model, OTHER, NOTICE).ask("Quel préavis ?")
    assert answer.status is AnswerStatus.ANSWERED
    assert [(s.number, s.passage.number) for s in answer.sources] == [(1, "L1234-1")]


def test_irrelevant_sources_lead_to_abstention_without_drafting() -> None:
    model = ScriptedModel('{"pertinentes": []}')
    answer = assistant(model, OTHER).ask("Quelle amende pour excès de vitesse ?")
    assert answer.status is AnswerStatus.NO_SOURCE
    assert answer.sources == []
    assert len(model.calls) == 1


def test_empty_index_does_not_call_the_model() -> None:
    model = ScriptedModel()
    assert assistant(model).ask("Une question ?").status is AnswerStatus.NO_SOURCE
    assert model.calls == []


def test_refused_draft_is_corrected_once_with_the_reasons() -> None:
    model = ScriptedModel('{"pertinentes": [1]}', "Un mois, selon l'article L. 9999-9 [1].", "Un mois [1].")
    answer = assistant(model, NOTICE).ask("Quel préavis ?")
    assert answer.status is AnswerStatus.ANSWERED
    assert "L9999-9" in model.calls[-1][1]


def test_answer_still_wrong_after_correction_is_never_shown() -> None:
    model = ScriptedModel('{"pertinentes": [1]}', "Sans source.", "Toujours sans source.")
    answer = assistant(model, NOTICE).ask("Quel préavis ?")
    assert answer.status is AnswerStatus.UNVERIFIED
    assert "Toujours sans source" not in answer.text
    assert [s.passage.number for s in answer.sources] == ["L1234-1"]


def test_missing_reference_is_reported() -> None:
    model = ScriptedModel('{"pertinentes": []}')
    answer = assistant(model, OTHER).ask("Que dit l'article 121-3 du code pénal ?")
    assert answer.missing_references == ["article 121-3 — Code pénal"]
    assert "121-3" in answer.text


def test_audience_changes_the_instructions() -> None:
    model = ScriptedModel('{"pertinentes": [1]}', "Un mois [1].")
    assistant(model, NOTICE).ask("Quel préavis ?", audience=Audience.PROFESSIONAL)
    assert "magistrats" in model.calls[-1][0]


def test_embedding_outage_falls_back_to_full_text() -> None:
    class DownEmbedder(FakeEmbedder):
        def embed_query(self, text: str) -> list[float]:
            raise ProviderError("panne")

    repository = FakeRepository(NOTICE)
    result = Retriever(repository, DownEmbedder()).retrieve("Quel préavis ?")
    assert result.passages == [NOTICE]
    assert repository.vectors == [None]


def test_selection_parsing() -> None:
    assert parse_selection('```json\n{"pertinentes": [3, 1, 9]}\n```', 4) == [1, 3]
    assert parse_selection('{"pertinentes": []}', 4) == []
    assert parse_selection("je ne sais pas", 2) == [1, 2]
