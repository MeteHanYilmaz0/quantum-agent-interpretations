"""GRW (Ghirardi-Rimini-Weber) spontaneous collapse backend."""

from __future__ import annotations

import math

import torch
from torch import Tensor

from backends.base import InterpretationCapabilities
from core.quantum_kernel import DTYPE


class GRWBackend:
    """Scale-dependent spontaneous localization backend."""

    name: str = "grw"
    supports_branching: bool = False
    is_stochastic: bool = True

    def __init__(
        self,
        collapse_rate_lambda: float = 0.05,
        lab_scale_N: int = 1,
        interaction_time: float = 1.0,
    ) -> None:
        self.collapse_rate_lambda = float(collapse_rate_lambda)
        self.lab_scale_N = int(lab_scale_N)
        self.interaction_time = float(interaction_time)

    def survival_probability(self, lab_scale_N: int | None = None) -> float:
        n_val = self.lab_scale_N if lab_scale_N is None else int(lab_scale_N)
        return math.exp(-self.collapse_rate_lambda * n_val * self.interaction_time)

    def critical_scale_n(self, target_survival: float = 0.5) -> float:
        return -math.log(target_survival) / (
            self.collapse_rate_lambda * self.interaction_time
        )

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=self.name,
            supports_branching=False,
            is_stochastic=True,
            allows_inter_agent_fact_pasting=True,
            extra={
                "lambda": self.collapse_rate_lambda,
                "lab_scale_N": self.lab_scale_N,
                "p_survive": self.survival_probability(),
            },
        )

    def apply_grw_dephasing_channel(
        self,
        rho: Tensor,
        pointer_qubits: list[int],
        n_qubits: int,
        lab_scale_N: int | None = None,
    ) -> Tensor:
        """Apply GRW ensemble channel: p_surv * rho + (1 - p_surv) * sum_m P_m rho P_m."""
        p_surv = self.survival_probability(lab_scale_N)
        if p_surv > 1.0 - 1e-12:
            return rho

        # Dephase off-diagonals between distinct pointer_qubits bitstrings
        dim = 1 << n_qubits
        dephased = torch.zeros_like(rho)
        # Group basis indices by their bits on pointer_qubits
        groups: dict[tuple[int, ...], list[int]] = {}
        for idx in range(dim):
            key = tuple((idx >> (n_qubits - 1 - q)) & 1 for q in pointer_qubits)
            groups.setdefault(key, []).append(idx)

        for indices in groups.values():
            idx_t = torch.tensor(indices, dtype=torch.long)
            sub = rho.index_select(0, idx_t).index_select(1, idx_t)
            for local_i, gi in enumerate(indices):
                for local_j, gj in enumerate(indices):
                    dephased[gi, gj] = sub[local_i, local_j]

        return p_surv * rho + (1.0 - p_surv) * dephased

    def wigner_friend_interference_prob(
        self, gamma: float, lab_scale_N: int | None = None
    ) -> float:
        p_surv = self.survival_probability(lab_scale_N)
        visibility = (1.0 - float(gamma)) * p_surv
        return 0.5 * (1.0 + visibility)
