import json

import pytest
from test_graph import FakeRepository

from builders import CIVIL, FakeEmbedder, ScriptedModel
from legi_rag.domain.models import Passage, SourceKind
from legi_rag.domain.ports import Completion, ProviderError
from legi_rag.retrieval.rewriting import QuestionRewriter, parse_rewriting
from legi_rag.retrieval.service import Retriever

QUESTION = "L'arbre d'à côté dépasse chez moi, que faire ?"


def civil(num: str) -> Passage:
    return Passage(f"{num}#0", num, SourceKind.ARTICLE, "Code civil", num, "texte", "", None, 0.05, CIVIL)


class Repository(FakeRepository):
    """La recherche ne trouve que l'article 1 ; l'article 673 existe, mais seulement par son numéro."""

    def __init__(self) -> None:
        super().__init__(civil("1"))
        self.queries: list[str] = []

    def search_articles(self, query, vector, k, text_ids=None):  # type: ignore[no-untyped-def]
        self.queries.append(query)
        return super().search_articles(query, vector, k, text_ids)

    def cited_articles(self, references):  # type: ignore[no-untyped-def]
        return {key: civil("673") for key in references if key == ("673", CIVIL)}


def reply(*articles: str) -> str:
    return json.dumps({"termes": "branches avançant sur la propriété voisine", "articles": list(articles)})


def test_the_question_is_also_searched_in_the_words_of_the_law() -> None:
    repository = Repository()
    rewriter = QuestionRewriter(ScriptedModel(reply("article 673 du code civil")))
    result = Retriever(repository, FakeEmbedder(), rewriter).retrieve(QUESTION)
    assert repository.queries == [QUESTION, "branches avançant sur la propriété voisine"]
    assert {p.number for p in result.passages} == {"1", "673"}


def test_an_invented_article_never_becomes_a_source_nor_a_missing_reference() -> None:
    rewriter = QuestionRewriter(ScriptedModel(reply("article 99999 du code civil")))
    result = Retriever(Repository(), FakeEmbedder(), rewriter).retrieve(QUESTION)
    assert [p.number for p in result.passages] == ["1"]
    assert result.missing_references == []


def test_proposed_articles_respect_the_chosen_texts() -> None:
    rewriter = QuestionRewriter(ScriptedModel(reply("article 673 du code civil")))
    result = Retriever(Repository(), FakeEmbedder(), rewriter).retrieve(QUESTION, text_ids=["autre"])
    assert "673" not in {p.number for p in result.passages}


def test_search_continues_when_the_model_is_down() -> None:
    class Down:
        name = "en panne"

        def complete(self, system: str, user: str, *, json_output: bool = False) -> Completion:
            raise ProviderError("HTTP 503")

    repository = Repository()
    Retriever(repository, FakeEmbedder(), QuestionRewriter(Down())).retrieve(QUESTION)
    assert repository.queries == [QUESTION]


@pytest.mark.parametrize(
    "text", ["", "désolé", "{", "[]", '{"termes": 3, "articles": "x"}', '{"articles": [1, null]}']
)
def test_unreadable_output_gives_no_rewriting(text: str) -> None:
    rewriting = parse_rewriting(text)
    assert (rewriting.terms, rewriting.articles) == ("", ())


def test_only_articles_of_the_indexed_texts_are_kept_and_the_output_is_bounded() -> None:
    names = ["article L. 121-1 du code de la consommation", "article 9", "article 673 du code civil"]
    rewriting = parse_rewriting(json.dumps({"termes": "mot " * 500, "articles": names}))
    assert [r.key for r in rewriting.articles] == ["673"]
    assert len(rewriting.terms) <= 400
