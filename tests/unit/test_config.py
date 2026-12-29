from typing import Any

import pytest

from legi_rag.config import Provider, Settings


@pytest.mark.parametrize(
    ("provider", "options", "leaves"),
    [
        ("local", {}, False),
        ("local", {"local_llm_url": "http://10.0.3.7:8000/v1"}, False),
        ("local", {"local_llm_url": "https://modeles.example.com/v1"}, True),
        ("local", {"local_llm_url": "https://8.8.8.8/v1"}, True),
        ("local", {"embedder": "gemini"}, True),
        ("local", {"DATABASE_URL": "postgresql://u:p@aws-0-eu-west-3.pooler.supabase.com:5432/x"}, True),
        ("local", {"DATABASE_URL": "postgresql://localhost/x?host=db.example.com"}, True),
        ("local", {"DATABASE_URL": "host=db.example.com dbname=x"}, True),
        ("local", {"DATABASE_URL": "postgresql://postgres:postgres@127.0.0.1:5598/x?sslmode=disable"}, False),
        ("local", {"langfuse_public_key": "pk", "langfuse_capture_content": True}, True),
        ("local", {"langfuse_public_key": "pk"}, False),
        ("local", {"query_rewriter": "local"}, False),
        ("local", {"query_rewriter": "gemini"}, True),
        ("gemini", {}, True),
        ("claude", {}, True),
    ],
)
def test_page_never_hides_that_the_question_leaves(
    provider: Provider, options: dict[str, Any], leaves: bool
) -> None:
    settings = Settings(_env_file=None, **{"DATABASE_URL": "postgresql://localhost/x", **options})
    assert settings.question_leaves(provider) is leaves
