"""Provider-agnostic LLM interface and offline deterministic MockProvider.

Phase 1 includes MockProvider only (no external API calls, no API keys,
no network). Real adapters (e.g., GeminiProvider or ClaudeProvider) will
implement LLMProvider in a later human-approved phase.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Message:
    role: str  # "system" | "user" | "assistant" | "tool"
    content: str


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_schema: Mapping[str, Any]


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: Mapping[str, Any]


@dataclass(frozen=True)
class LLMResponse:
    text: str
    tool_calls: tuple[ToolCall, ...] = ()
    provider_name: str = "mock"
    metadata: Mapping[str, Any] = field(default_factory=dict)


class LLMProvider(ABC):
    """Minimal provider-agnostic interface for future LLM backends."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier for the provider."""

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
    ) -> LLMResponse:
        """Generate a response or structured tool call from messages."""


class MockProvider(LLMProvider):
    """Deterministic, 100% offline mock provider for Phase 1 & all tests.

    Never accesses the network or environment secrets. Accepts an optional
    ``responder`` callback for unit tests that want to simulate specific
    model outputs or adversarial responses.
    """

    def __init__(
        self,
        responder: Callable[[str, Sequence[Message], Sequence[ToolSpec]], LLMResponse] | None = None,
    ) -> None:
        self._responder = responder

    @property
    def name(self) -> str:
        return "mock"

    def generate(
        self,
        system_prompt: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
    ) -> LLMResponse:
        if self._responder is not None:
            return self._responder(system_prompt, messages, tools)

        # Default deterministic echo of the orchestrator's grounded draft
        for msg in reversed(messages):
            if msg.role == "assistant" and msg.content.strip():
                return LLMResponse(text=msg.content, provider_name=self.name)
        last_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
        return LLMResponse(
            text=f"[mock] Grounded response prepared for query: {last_user[:120]}",
            provider_name=self.name,
        )
