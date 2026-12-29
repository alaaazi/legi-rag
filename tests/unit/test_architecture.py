"""Le sens des dépendances décrit dans docs/architecture.md, vérifié sur les imports réels."""

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).parents[2] / "src" / "legi_rag"
SHARED = {"xml_text"}
ALLOWED = {
    "domain": set(),
    "ingestion": {"domain"},
    "retrieval": {"domain"},
    "assistant": {"domain", "retrieval"},
    "drafting": {"domain"},
    # les adaptateurs implémentent les contrats de domain et de ingestion
    "adapters": {"domain", "ingestion", "config"},
}


def imported_packages(file: Path) -> set[str]:
    package = file.relative_to(SRC).parts[:-1]
    found: set[str] = set()
    for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = ("legi_rag", *package)[: len(package) + 2 - node.level] if node.level else ()
            names = [".".join((*base, node.module or "")).rstrip(".")]
        else:
            continue
        found |= {n.split(".")[1] for n in names if n.startswith("legi_rag.")}
    return found


@pytest.mark.parametrize("package", ALLOWED)
def test_layers_only_depend_on_what_the_documentation_says(package: str) -> None:
    for file in (SRC / package).rglob("*.py"):
        extra = imported_packages(file) - ALLOWED[package] - SHARED - {package}
        assert not extra, f"{file.relative_to(SRC)} importe {extra}"
