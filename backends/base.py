"""Abstract protocol for quantum interpretation backends."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class InterpretationCapabilities:
    name: str
    supports_branching: bool
    is_stochastic: bool
    allows_inter_agent_fact_pasting: bool
    extra: dict[str, Any] = field(default_factory=dict)


class InterpretationBackend(Protocol):
    name: str
    supports_branching: bool
    is_stochastic: bool

    def capabilities(self) -> InterpretationCapabilities: ...
