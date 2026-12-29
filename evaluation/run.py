"""Évaluation, sur la base configurée dans .env.

python -m evaluation.run retrieval [--jeu test]     le bon article est-il trouvé, et à quel rang ?
python -m evaluation.run answers                    les réponses sont-elles sourcées, et les refus justes ?
python -m evaluation.run references                 le contrôle de références se trompe-t-il sur de vrais arrêts ?
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from legi_rag.assistant.models import Answer, AnswerStatus, Audience
from legi_rag.container import Container
from legi_rag.domain.models import Passage, SourceKind
from legi_rag.domain.ports import Embedder
from legi_rag.domain.references import normalize_num
from legi_rag.drafting.reference_check import ReferenceStatus
from legi_rag.retrieval.service import Retriever

HERE = Path(__file__).parent


def load(name: str) -> list[dict[str, Any]]:
    lines = (HERE / name).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def rank(passages: Iterable[Passage], text_id: str, articles: Iterable[str]) -> int | None:
    """Rang du premier article attendu, parmi les articles et dans le bon texte."""
    expected = {normalize_num(a) for a in articles}
    laws = [p for p in passages if p.kind is SourceKind.ARTICLE]
    return next(
        (i for i, p in enumerate(laws, 1) if p.text_id == text_id and normalize_num(p.number or "") in expected),
        None,
    )


def metrics(ranks: list[int | None]) -> dict[str, float]:
    n = len(ranks) or 1
    return {
        "questions": len(ranks),
        "rang 1": sum(r == 1 for r in ranks) / n,
        "rang ≤ 3": sum(r is not None and r <= 3 for r in ranks) / n,
        "rang ≤ 8": sum(r is not None and r <= 8 for r in ranks) / n,
        "MRR": sum(1 / r for r in ranks if r) / n,
    }


def _line(name: str, values: dict[str, float]) -> str:
    cells = [f"{int(values['questions'])}", *(f"{values[k]:.0%}" for k in ("rang 1", "rang ≤ 3", "rang ≤ 8"))]
    return f"| {name} | {' | '.join(cells)} | {values['MRR']:.2f} |"


def evaluate_retrieval(container: Container, subset: str | None) -> bool:
    questions = [q for q in load("questions_recherche.jsonl") if subset in (None, q["jeu"])]
    # les embeddings d'abord, en parallèle : seule cette étape attend le réseau
    with ThreadPoolExecutor(8) as executor:
        vectors = list(executor.map(lambda q: container.embedder.embed_query(q["question"]), questions))
    by_question = dict(zip((q["question"] for q in questions), vectors, strict=True))
    repository = container.repository
    repository.check_embedding_model(container.embedder.name)
    embedder = _Precomputed(container.embedder, by_question)
    retriever = Retriever(repository, embedder)
    systems: dict[str, Callable[[dict[str, Any]], list[Passage]]] = {
        "plein texte seul": lambda q: repository.search_articles(q["question"], None, 8),
        "vecteurs seuls": lambda q: repository.search_articles("", by_question[q["question"]], 8),
        "recherche complète": lambda q: retriever.retrieve(q["question"], decisions=0).passages,
    }
    if container.rewriter:  # un appel au modèle de langage par question
        rewriting = Retriever(repository, embedder, container.rewriter)
        systems["avec reformulation"] = lambda q: rewriting.retrieve(q["question"], decisions=0).passages
    print("| Système | Questions | Rang 1 | Rang ≤ 3 | Rang ≤ 8 | MRR |\n|---|---|---|---|---|---|")
    ranks: dict[str, list[int | None]] = {}
    for name, system in systems.items():
        ranks[name] = [rank(system(q), q["text_id"], q["articles"]) for q in questions]
        print(_line(name, metrics(ranks[name])))
    final = ranks[name]  # le système le plus complet
    for kind in dict.fromkeys(q["type"] for q in questions):
        selected = [r for r, q in zip(final, questions, strict=True) if q["type"] == kind]
        print(_line(f"… dont {kind}", metrics(selected)))
    for r, q in zip(final, questions, strict=True):
        if r is None or r > 3:
            print(f"à revoir : rang {r} — {q['question']} (attendu : {', '.join(q['articles'])})")
    return metrics(final)["rang ≤ 8"] >= 0.9


class _Precomputed:
    """Vecteurs des questions calculés d'avance ; ceux des reformulations le sont à la demande."""

    def __init__(self, embedder: Embedder, vectors: dict[str, list[float]]) -> None:
        self.name = embedder.name
        self._embedder = embedder
        self._vectors = vectors

    def embed_query(self, text: str) -> list[float]:
        return self._vectors.get(text) or self._embedder.embed_query(text)

    def embed_documents(self, texts: Any) -> list[list[float]]:
        raise NotImplementedError


def judge(case: dict[str, Any], answer: Answer) -> list[str]:
    """Écarts entre la réponse et ce qui est attendu. Des règles, pas un modèle qui note un modèle."""
    if case["attendu"] == "abstention":
        return [] if answer.status is not AnswerStatus.ANSWERED else ["a répondu au lieu de s'abstenir"]
    if answer.status is not AnswerStatus.ANSWERED:
        return [f"n'a pas répondu ({answer.status.value}) {answer.problems}"]
    cited = {normalize_num(s.passage.number or "") for s in answer.sources}
    gaps = []
    if not cited & {normalize_num(a) for a in case["articles"]}:
        gaps.append(f"ne cite pas {case['articles']}")
    text = answer.text.lower()
    gaps += [
        f"ne dit pas « {' / '.join(options)} »"
        for options in case["contient"]
        if not any(o in text for o in options)
    ]
    return gaps


def evaluate_answers(container: Container, report: Path | None) -> bool:
    cases = load("questions_reponses.jsonl")
    assistant = container.assistant

    def run(case: dict[str, Any]) -> tuple[Answer, float]:
        started = time.monotonic()
        answer = assistant.ask(case["question"], audience=Audience(case.get("profil", "justiciable")))
        return answer, time.monotonic() - started

    with ThreadPoolExecutor(6) as executor:
        results = list(executor.map(run, cases))
    failures = 0
    records = []
    for case, (answer, seconds) in zip(cases, results, strict=True):
        gaps = judge(case, answer)
        failures += bool(gaps)
        print(f"{'ÉCHEC' if gaps else 'ok':<6}{case['question']}" + (f" → {' ; '.join(gaps)}" if gaps else ""))
        records.append(
            {**case, "statut": answer.status.value, "reponse": answer.text, "ecarts": gaps, "s": seconds}
        )
    if report:
        report.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    median = statistics.median(s for _, s in results)
    print(f"\n{len(cases) - failures}/{len(cases)} réussies, {median:.1f} s par réponse (médiane)")
    return failures == 0


def evaluate_references(container: Container, decisions: int = 300) -> bool:
    """Contrôle de vrais arrêts publiés depuis 2023 : presque toutes leurs références doivent exister.

    Ce qui reste « introuvable » est un article abrogé depuis, une coquille de l'arrêt ou une erreur de lecture :
    la liste est affichée pour être relue.
    """
    with container.pool.connection() as conn:
        rows = conn.execute(
            """select title, string_agg(content, E'\\n' order by chunk_index) from public.juri_chunks
               where fund = 'cass' and decision_date >= '2023-01-01'
               group by decision_id, title order by md5(decision_id) limit %s""",
            (decisions,),
        ).fetchall()
    tally: Counter[ReferenceStatus] = Counter()
    for title, content in rows:
        for checked in container.reference_checker.check(content):
            if checked.reference.startswith("n° "):
                continue
            tally[checked.status] += 1
            if checked.status is ReferenceStatus.NOT_FOUND:
                print(f"introuvable : {checked.reference} ({title})")
    found = sum(tally[s] for s in (ReferenceStatus.IN_FORCE, ReferenceStatus.ENDING, ReferenceStatus.FUTURE))
    concluded = found + tally[ReferenceStatus.NOT_FOUND]
    print(
        f"\n{len(rows)} arrêts, {tally.total()} références : "
        + ", ".join(f"{s} {n}" for s, n in tally.most_common())
    )
    print(f"{found}/{concluded} références vérifiables retrouvées dans les textes en vigueur")
    return concluded > 0 and found / concluded >= 0.95


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("suite", choices=["retrieval", "answers", "references"])
    parser.add_argument("--jeu", choices=["reglage", "test"], help="moitié des questions de recherche")
    parser.add_argument("--rapport", type=Path, help="fichier JSON avec les réponses complètes")
    args = parser.parse_args()
    container = Container()
    try:
        if args.suite == "retrieval":
            return 0 if evaluate_retrieval(container, args.jeu) else 1
        if args.suite == "references":
            return 0 if evaluate_references(container) else 1
        return 0 if evaluate_answers(container, args.rapport) else 1
    finally:
        container.close()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
