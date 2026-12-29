"""Réponse de l'assistant."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from legi_rag.domain.models import Passage


class Audience(StrEnum):
    CITIZEN = "justiciable"
    PROFESSIONAL = "professionnel"  # magistrats, greffes


class AnswerStatus(StrEnum):
    ANSWERED = "repondu"
    NO_SOURCE = "sans_source"  # la base ne couvre pas la question
    UNVERIFIED = "non_verifie"  # une réponse a été rédigée puis écartée par les contrôles


@dataclass(frozen=True, slots=True)
class CitedSource:
    number: int
    passage: Passage


@dataclass(frozen=True, slots=True)
class Answer:
    status: AnswerStatus
    text: str
    sources: list[CitedSource] = field(default_factory=list)
    missing_references: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
