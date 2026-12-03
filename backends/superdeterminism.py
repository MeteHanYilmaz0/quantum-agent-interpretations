"""Superdeterminism interpretation backend.

Superdeterminism preserves Locality (L), Single Outcome (S), and Realism (R),
but violates Measurement Independence (I) by introducing statistical correlation
M in [0, 1] between hidden variables lambda and detector settings (a, b):
P(a, b | lambda) != P(a, b).
"""

from __future__ import annotations

import math
from typing import Any

from backends.base import InterpretationCapabilities


class SuperdeterminismBackend:
    name = "superdeterminism"
    supports_branching = False
    is_stochastic = False

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=self.name,
            supports_branching=self.supports_branching,
            is_stochastic=self.is_stochastic,
            allows_inter_agent_fact_pasting=True,
            extra={
                "violated_bell_axiom": "I",
                "hidden_variable_mechanism": "measurement_dependent_initial_conditions",
                "requires_fine_tuning": True,
            },
        )

    def chsh_with_measurement_dependence(self, measurement_corr: float) -> dict[str, Any]:
        """Compute CHSH S and win probability as a function of measurement dependence M in [0, 1].

        Hall (2010) bound for measurement dependence M:
            S_max(M) = min(4.0, 2.0 + 2.0 * M)
        At M = 0 (Measurement Independence holds): S = 2.0 (Bell bound).
        At M = sqrt(2) - 1 ~= 0.4142: S = 2*sqrt(2) ~= 2.8284 (Tsirelson bound).
        At M = 1.0 (total superdeterministic conspiracy): S = 4.0 (PR-box algebraic max).
        """
        m_val = max(0.0, min(1.0, float(measurement_corr)))
        s_val = min(4.0, 2.0 + 2.0 * m_val)
        p_win = 0.5 + s_val / 8.0
        fine_tuning_bits = -math.log2(max(1e-6, 1.0 - m_val)) if m_val < 1.0 else 20.0
        return {
            "measurement_corr": float(m_val),
            "S": float(s_val),
            "p_win": float(p_win),
            "fine_tuning_bits": float(fine_tuning_bits),
            "violates_bell": s_val > 2.0 + 1e-9,
            "exceeds_tsirelson": s_val > 2.0 * math.sqrt(2.0) + 1e-9,
        }
