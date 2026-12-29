"""Ligne de commande : `legi-rag --help`."""

from __future__ import annotations

import datetime as dt
import json
import logging
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated

import typer

from legi_rag.adapters.postgres import EmbeddingModelMismatchError, migrate
from legi_rag.assistant.models import Audience
from legi_rag.container import Container
from legi_rag.domain.models import Fund
from legi_rag.domain.ports import ProviderError
from legi_rag.drafting.docx import UnreadableDocumentError, read_docx
from legi_rag.ingestion.pipeline import ArchiveReport
from legi_rag.ingestion.scope import Scope

app = typer.Typer(no_args_is_help=True, help="Recherche et réponses sourcées en droit français.")
ingest = typer.Typer(no_args_is_help=True, help="Chargement et mise à jour depuis la DILA.")
app.add_typer(ingest, name="ingest")

Funds = Annotated[list[Fund], typer.Option("--fonds", help="Répéter l'option pour plusieurs fonds.")]
Judicial = Annotated[
    bool, typer.Option("--judiciaire/--tout", help="Textes d'usage courant en juridiction, ou tout LEGI.")
]
Since = Annotated[
    dt.datetime | None, typer.Option("--depuis", formats=["%Y-%m-%d"], help="Décisions rendues depuis.")
]
Jurisdictions = Annotated[
    list[str] | None, typer.Option("--juridiction", help="Ex. « Cour d'appel de Paris ». Fonds CAPP.")
]


@contextmanager
def _container() -> Iterator[Container]:
    """Ouvre les composants et traduit les erreurs prévues en message court, code de sortie 1."""
    container = Container()
    logging.basicConfig(level=container.settings.log_level, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    try:
        yield container
    except (ProviderError, EmbeddingModelMismatchError, UnreadableDocumentError, RuntimeError) as error:
        typer.secho(f"Erreur : {error}", fg="red", err=True)
        raise typer.Exit(1) from error
    finally:
        container.close()


def _scope(fund: Fund, judicial: bool, since: dt.datetime | None, jurisdictions: list[str] | None) -> Scope:
    if fund is Fund.LEGI:
        return Scope.judicial() if judicial else Scope()
    only = frozenset(jurisdictions or ()) if fund is Fund.CAPP else frozenset()
    return Scope(decided_since=since.date() if since else None, jurisdictions=only)


def _show(reports: list[ArchiveReport]) -> None:
    for r in reports:
        state = (
            "déjà appliquée"
            if r.skipped
            else (f"{r.upserted} documents, {r.deleted} retirés, {r.embedded_chunks} embeddings")
        )
        typer.echo(f"{r.archive} : {state}")
    if not reports:
        typer.echo("Rien de nouveau.")


@app.command("migrate")
def migrate_command(
    directory: Annotated[Path, typer.Option("--dossier")] = Path("supabase/migrations"),
) -> None:
    """Crée ou met à jour les tables."""
    with _container() as c:
        applied = migrate(c.pool, directory)
        typer.echo("\n".join(applied) if applied else "Base déjà à jour.")


@ingest.command("init")
def ingest_init(
    funds: Funds = [Fund.LEGI],  # noqa: B006  # typer copie la valeur
    judicial: Judicial = True,
    since: Since = None,
    jurisdictions: Jurisdictions = None,
    keep: Annotated[bool, typer.Option("--garder", help="Conserver les archives.")] = False,
) -> None:
    """Premier chargement : archive globale, puis toutes les incrémentales publiées depuis."""
    with _container() as c:
        for fund in funds:
            _show(c.sync.initialise(fund, _scope(fund, judicial, since, jurisdictions), keep=keep))


@ingest.command("update")
def ingest_update(
    funds: Funds = [Fund.LEGI],  # noqa: B006
    judicial: Judicial = True,
    since: Since = None,
    jurisdictions: Jurisdictions = None,
) -> None:
    """Mise à jour quotidienne : les incrémentales pas encore appliquées."""
    with _container() as c:
        for fund in funds:
            _show(c.sync.update(fund, _scope(fund, judicial, since, jurisdictions)))


@ingest.command("apply")
def ingest_apply(
    path: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
    fund: Annotated[Fund, typer.Option("--fonds")] = Fund.LEGI,
    judicial: Judicial = True,
    since: Since = None,
    jurisdictions: Jurisdictions = None,
    force: Annotated[bool, typer.Option("--force", help="Même si l'archive a déjà été appliquée.")] = False,
) -> None:
    """Applique une archive locale."""
    with _container() as c:
        _show([c.pipeline.apply(path, fund, _scope(fund, judicial, since, jurisdictions), force=force)])


@app.command()
def stats() -> None:
    """Contenu de la base."""
    with _container() as c:
        typer.echo(json.dumps(c.index.stats(), ensure_ascii=False, indent=2))


@app.command()
def ask(
    question: str,
    audience: Annotated[Audience, typer.Option("--profil")] = Audience.CITIZEN,
) -> None:
    """Pose une question."""
    with _container() as c:
        answer = c.assistant.ask(question, audience=audience)
        typer.echo(answer.text)
        for source in answer.sources:
            typer.echo(f"\n[{source.number}] {source.passage.label}\n    {source.passage.url}")


@app.command("verifier")
def check_references(path: Annotated[Path, typer.Argument(exists=True, dir_okay=False)]) -> None:
    """Contrôle les articles et pourvois visés dans un projet (.docx ou .txt). Sans IA.

    Code de sortie 2 si au moins une référence est à vérifier.
    """
    with _container() as c:
        text = read_docx(path) if path.suffix.lower() == ".docx" else path.read_text(encoding="utf-8")
        results = c.reference_checker.check(text)
        for r in results:
            mark = "À VÉRIFIER" if r.needs_review else "ok"
            typer.echo(f"{mark:<11}{r.reference} : {r.status.value}" + (f" ({r.detail})" if r.detail else ""))
            if r.excerpt:
                typer.echo(f"{'':<11}« {r.excerpt} »")
        to_review = sum(r.needs_review for r in results)
        typer.echo(f"\n{len(results)} référence(s), {to_review} à vérifier.")
    if to_review:
        raise typer.Exit(2)


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # la console Windows n'est pas en UTF-8 par défaut
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    app()


if __name__ == "__main__":
    main()
