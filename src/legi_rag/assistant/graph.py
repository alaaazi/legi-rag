"""L'enchaînement d'une réponse, sous forme de graphe d'états (LangGraph).

rechercher ─► trier ─┬─► rédiger ─► contrôler ─┬─► fin
                     │       ▲                 ├─► rédiger (une correction, avec les défauts relevés)
                     └─► s'abstenir ◄──────────┘   sinon s'abstenir
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Sequence
from typing import Any, Literal, TypedDict, cast

from langgraph.graph import END, START, StateGraph

from legi_rag.domain.models import Passage
from legi_rag.domain.ports import LanguageModel, Tracer
from legi_rag.retrieval.service import Retriever

from .models import Answer, AnswerStatus, Audience, CitedSource
from .prompts import ASSESS_SYSTEM, answer_system, build_user_prompt
from .verification import cited_numbers, find_problems

log = logging.getLogger(__name__)
MAX_DRAFTS = 2


class State(TypedDict, total=False):
    question: str
    audience: Audience
    articles: int
    decisions: int
    text_ids: Sequence[str] | None
    jurisdiction: str | None
    passages: list[Passage]
    missing_references: list[str]
    draft: str
    drafts: int
    problems: list[str]
    answer: Answer


def parse_selection(text: str, count: int) -> list[int]:
    """Numéros retenus par le tri. Une sortie illisible garde tout : les contrôles aval restent actifs."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        numbers = json.loads(match.group(0))["pertinentes"] if match else None
        if isinstance(numbers, list):
            return sorted({int(n) for n in numbers if 1 <= int(n) <= count})
    except (KeyError, TypeError, ValueError):
        pass
    log.warning("tri des sources illisible, toutes sont gardées")
    return list(range(1, count + 1))


class LegalAssistant:
    def __init__(self, retriever: Retriever, model: LanguageModel, tracer: Tracer) -> None:
        self._retriever = retriever
        self._model = model
        self._tracer = tracer
        self._graph = self._build()

    @property
    def model_name(self) -> str:
        return self._model.name

    def ask(
        self,
        question: str,
        *,
        audience: Audience = Audience.CITIZEN,
        articles: int = 8,
        decisions: int = 4,
        text_ids: Sequence[str] | None = None,
        jurisdiction: str | None = None,
    ) -> Answer:
        state: State = {
            "question": question,
            "audience": audience,
            "articles": articles,
            "decisions": decisions,
            "text_ids": text_ids,
            "jurisdiction": jurisdiction,
            "drafts": 0,
            "problems": [],
        }
        with self._tracer.span("question", input=question, audience=audience.value) as span:
            answer = cast("State", self._graph.invoke(state))["answer"]
            span.update(output=answer.text, status=answer.status.value, problems=len(answer.problems))
        return answer

    def _build(self) -> Any:
        graph = StateGraph(State)
        graph.add_node("retrieve", self._retrieve)
        graph.add_node("assess", self._assess)
        graph.add_node("draft_answer", self._draft)
        graph.add_node("verify", self._verify)
        graph.add_node("abstain", self._abstain)
        graph.add_edge(START, "retrieve")
        graph.add_conditional_edges("retrieve", self._has_passages, {"yes": "assess", "no": "abstain"})
        graph.add_conditional_edges("assess", self._has_passages, {"yes": "draft_answer", "no": "abstain"})
        graph.add_edge("draft_answer", "verify")
        graph.add_conditional_edges(
            "verify", self._after_verification, {"done": END, "retry": "draft_answer", "abstain": "abstain"}
        )
        graph.add_edge("abstain", END)
        return graph.compile()

    # --- étapes ---------------------------------------------------------------------------------------

    def _retrieve(self, state: State) -> State:
        with self._tracer.span("rechercher") as span:
            result = self._retriever.retrieve(
                state["question"],
                articles=state["articles"],
                decisions=state["decisions"],
                text_ids=state["text_ids"],
                jurisdiction=state["jurisdiction"],
            )
            span.update(sources=[p.chunk_id for p in result.passages])
        return {"passages": result.passages, "missing_references": result.missing_references}

    def _assess(self, state: State) -> State:
        passages = state["passages"]
        prompt = build_user_prompt(state["question"], passages, missing_references=state["missing_references"])
        with self._tracer.span("trier", model=self._model.name) as span:
            completion = self._model.complete(ASSESS_SYSTEM, prompt, json_output=True)
            kept = parse_selection(completion.text, len(passages))
            span.update(usage=completion.usage, kept=len(kept))
        return {"passages": [passages[n - 1] for n in kept]}

    def _draft(self, state: State) -> State:
        prompt = build_user_prompt(
            state["question"],
            state["passages"],
            missing_references=state["missing_references"],
            problems=state["problems"],
        )
        with self._tracer.span("rediger", model=self._model.name) as span:
            completion = self._model.complete(answer_system(state["audience"]), prompt)
            span.update(usage=completion.usage, output=completion.text)
        return {"draft": completion.text, "drafts": state["drafts"] + 1}

    def _verify(self, state: State) -> State:
        draft, passages = state["draft"], state["passages"]
        with self._tracer.span("controler") as span:
            problems = find_problems(draft, passages, state["question"])
            span.update(problems=len(problems))
        if problems:
            return {"problems": problems}
        sources = [CitedSource(n, passages[n - 1]) for n in cited_numbers(draft)]
        answer = Answer(AnswerStatus.ANSWERED, draft, sources, state["missing_references"])
        return {"problems": [], "answer": answer}

    def _abstain(self, state: State) -> State:
        missing = state.get("missing_references", [])
        problems = state.get("problems", [])
        if problems:
            text = (
                "Je n'ai pas pu rédiger une réponse entièrement vérifiée. "
                "Voici les textes à consulter directement."
            )
            sources = [CitedSource(n, p) for n, p in enumerate(state["passages"], 1)]
            return {"answer": Answer(AnswerStatus.UNVERIFIED, text, sources, missing, problems)}
        text = "La base ne contient pas de texte permettant de répondre à cette question."
        if missing:
            text += f" Références demandées et absentes : {', '.join(missing)}."
        return {"answer": Answer(AnswerStatus.NO_SOURCE, text, [], missing)}

    # --- aiguillages ----------------------------------------------------------------------------------

    @staticmethod
    def _has_passages(state: State) -> Literal["yes", "no"]:
        return "yes" if state["passages"] else "no"

    @staticmethod
    def _after_verification(state: State) -> Literal["done", "retry", "abstain"]:
        if not state["problems"]:
            return "done"
        return "retry" if state["drafts"] < MAX_DRAFTS else "abstain"
