"""Relational Quantum Mechanics (RQM) interpretation backend.

RQM (Rovelli, 1996) rejects observer-independent absolute facts (Axiom R):
quantum states and measurement outcomes are strictly relative to the
interacting physical system. Locality (L), Single Outcome (S) per interaction,
and Measurement Independence (I) are preserved, while inter-agent fact pasting
without physical interaction is forbidden (just as in QBism).
"""

from __future__ import annotations

import math
from typing import Any

from backends.base import InterpretationCapabilities


class RQMBackend:
    name = "rqm"
    supports_branching = False
    is_stochastic = True

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=self.name,
            supports_branching=self.supports_branching,
            is_stochastic=self.is_stochastic,
            allows_inter_agent_fact_pasting=False,
            extra={
                "violated_bell_axiom": "R",
                "ontology": "relational_facts_only",
                "observer_independent_realism": False,
            },
        )

    def relational_wigner_friend(self, gamma: float) -> dict[str, Any]:
        """Evaluate Wigner's friend under Relational Quantum Mechanics.

        Parameters
        ----------
        gamma : float
            External decoherence / interaction coupling in [0, 1] between
            Wigner and the Friend+System composite.
        """
        g = max(0.0, min(1.0, float(gamma)))
        wigner_coherence = 1.0 - g
        return {
            "gamma": float(g),
            "friend_has_definite_fact": True,
            "wigner_sees_coherence": float(wigner_coherence),
            "absolute_fact_exists": False,
            "allows_inter_agent_fact_pasting": False,
            "consistent_relativity": True,
            "chsh_relative_s": float(2.0 * math.sqrt(2.0)),
        }
