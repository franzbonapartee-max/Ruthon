from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class BrainConfig:
    """Model selection without coupling Ruthon to one AI vendor."""
    provider: str = "openai"
    model: str = "gpt-5.6"
    temperature: float | None = None


@dataclass(frozen=True)
class BrainRequest:
    goal: str
    observation: Any
    available_actions: tuple[str, ...]


@dataclass(frozen=True)
class BrainResponse:
    rationale: str
    actions: tuple[dict[str, Any], ...]
    done: bool = False


class Brain(Protocol):
    """Pluggable reasoning backend."""
    def decide(self, request: BrainRequest) -> BrainResponse: ...


class UnconfiguredBrain:
    """Placeholder until a real model adapter is configured."""
    def __init__(self, config: BrainConfig | None = None) -> None:
        self.config = config or BrainConfig()

    def decide(self, request: BrainRequest) -> BrainResponse:
        raise NotImplementedError(
            f"No brain adapter configured for provider={self.config.provider!r}, model={self.config.model!r}."
        )
