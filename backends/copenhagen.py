"""Copenhagen backend: stochastic projective collapse with configurable Heisenberg cut."""

from __future__ import annotations

from typing import Literal

import numpy as np
import torch
from torch import Tensor

from backends.base import InterpretationCapabilities
from core.quantum_kernel import (
    DTYPE,
    apply_cnot,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    ry,
)


class CopenhagenBackend:
    """Stochastic projective-collapse interpretation backend."""

    name: str = "copenhagen"
    supports_branching: bool = False
    is_stochastic: bool = True

    def __init__(
        self,
        heisenberg_cut: Literal["friend", "wigner"] = "friend",
        seed: int = 42,
    ) -> None:
        if heisenberg_cut not in ("friend", "wigner"):
            raise ValueError("heisenberg_cut must be 'friend' or 'wigner'")
        self.heisenberg_cut = heisenberg_cut
        self.rng = np.random.default_rng(seed)

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=f"{self.name}_{self.heisenberg_cut}_cut",
            supports_branching=False,
            is_stochastic=True,
            allows_inter_agent_fact_pasting=True,
            extra={"heisenberg_cut": self.heisenberg_cut},
        )

    def sample_qubit_measurement(self, theta: float, n_shots: int = 1) -> np.ndarray:
        """Prepare Ry(theta)|0> and perform projective Born sampling in Z basis."""
        psi = basis_state((0,))
        psi = apply_single_qubit_gate(psi, ry(theta), target=0, n_qubits=1)
        probs = np.abs(psi.detach().cpu().numpy()) ** 2
        probs = probs / probs.sum()
        return self.rng.choice([0, 1], size=n_shots, p=probs)

    def wigner_friend_interference_prob(self, gamma: float) -> float:
        """Return P_W(Phi+) under Copenhagen with configurable Heisenberg cut.

        - If cut == 'friend': Friend's measurement collapses S+F into |00> or |11>
          irreversibly, destroying coherence -> P_W(Phi+) = 0.5 regardless of gamma.
        - If cut == 'wigner': S+F+E remains coherent until Wigner's measurement
          -> P_W(Phi+) = 1 - gamma / 2.
        """
        if self.heisenberg_cut == "friend":
            return 0.5
        return 1.0 - 0.5 * float(gamma)
