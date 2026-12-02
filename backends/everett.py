"""Everett (Many-Worlds) backend: pure unitary evolution, zero randomness.

CRITICAL ZERO-CIRCULARITY INVARIANT:
This module contains NO random imports or stochastic sampling calls.
"""

from __future__ import annotations

import math
from typing import Sequence

import torch
from torch import Tensor

from backends.base import InterpretationCapabilities
from core.quantum_kernel import (
    DTYPE,
    BranchNode,
    active_branches,
    apply_cnot,
    apply_single_qubit_gate,
    basis_state,
    ry,
)


def _householder_from_e0(target_vec: Tensor) -> Tensor:
    """Build a unitary matrix U such that U |0> = target_vec (unit vector)."""
    dim = target_vec.shape[0]
    e0 = torch.zeros(dim, dtype=DTYPE)
    e0[0] = 1.0 + 0.0j
    diff = target_vec - e0
    norm_diff = torch.linalg.norm(diff)
    if float(norm_diff.item()) < 1e-12:
        return torch.eye(dim, dtype=DTYPE)
    # Handle real/complex phase so Householder is exact unitary
    if abs(target_vec[0].item()) > 1e-12:
        phase = target_vec[0] / abs(target_vec[0])
    else:
        phase = torch.tensor(1.0 + 0.0j, dtype=DTYPE)
    v = target_vec - phase * e0
    v_norm = torch.linalg.norm(v)
    if float(v_norm.item()) < 1e-12:
        return phase * torch.eye(dim, dtype=DTYPE)
    u = v / v_norm
    H = torch.eye(dim, dtype=DTYPE) - 2.0 * torch.outer(u, u.conj())
    return phase * H


class EverettBackend:
    """Pure unitary Everettian multiverse backend."""

    name: str = "everett"
    supports_branching: bool = True
    is_stochastic: bool = False

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=self.name,
            supports_branching=True,
            is_stochastic=False,
            allows_inter_agent_fact_pasting=True,
        )

    def prepare_and_measure_qubit(self, theta: float) -> tuple[Tensor, list[BranchNode]]:
        """Prepare Ry(theta)|0> on qubit 0 and entangle memory qubit 1 via CNOT."""
        psi = basis_state((0, 0))
        psi = apply_single_qubit_gate(psi, ry(theta), target=0, n_qubits=2)
        psi = apply_cnot(psi, control=0, target=1, n_qubits=2)
        branches = active_branches(psi, agent_qubits=[1], n_qubits=2)
        return psi, branches

    def apply_envariance_fine_graining(
        self, k_zero: int, m_total: int = 16
    ) -> tuple[Tensor, list[BranchNode]]:
        """Unitary Zurek-envariance micro-branching over M=16 environment states.

        System S (qubit 0), Memory M (qubit 1), Environment E (qubits 2..5).
        Quantized angle gives alpha = sqrt(k_zero/M), beta = sqrt((M-k_zero)/M).
        Controlled on S=0: |0000>_E -> (1/sqrt(k)) sum_{j=0}^{k-1} |j>_E
        Controlled on S=1: |0000>_E -> (1/sqrt(M-k)) sum_{j=k}^{M-1} |j>_E
        Every active micro-branch has identical norm 1/sqrt(M).
        """
        if m_total <= 0 or (m_total & (m_total - 1)) != 0:
            raise ValueError("m_total must be a positive power of 2")
        n_env = int(math.log2(m_total))
        n_qubits = 2 + n_env
        if not (0 <= k_zero <= m_total):
            raise ValueError(f"k_zero must be in [0, {m_total}], got {k_zero}")

        theta_q = 2.0 * math.acos(math.sqrt(k_zero / m_total))
        psi = basis_state((0,) * n_qubits)
        psi = apply_single_qubit_gate(psi, ry(theta_q), target=0, n_qubits=n_qubits)
        psi = apply_cnot(psi, control=0, target=1, n_qubits=n_qubits)

        # Build unitary U_0 and U_1 on the m_total-dim environment Hilbert space
        if k_zero > 0:
            t0 = torch.zeros(m_total, dtype=DTYPE)
            t0[:k_zero] = 1.0 / math.sqrt(k_zero)
            u0 = _householder_from_e0(t0)
        else:
            u0 = torch.eye(m_total, dtype=DTYPE)

        k_one = m_total - k_zero
        if k_one > 0:
            t1 = torch.zeros(m_total, dtype=DTYPE)
            t1[k_zero:] = 1.0 / math.sqrt(k_one)
            u1 = _householder_from_e0(t1)
        else:
            u1 = torch.eye(m_total, dtype=DTYPE)

        # Reshape psi into (S=2, M=2, E=m_total) and apply controlled unitaries
        psi_view = psi.reshape(2, 2, m_total)
        out = torch.zeros_like(psi_view)
        out[0] = psi_view[0] @ u0.T
        out[1] = psi_view[1] @ u1.T
        psi_out = out.reshape(-1)

        agent_qubits = list(range(1, n_qubits))
        branches = active_branches(psi_out, agent_qubits=agent_qubits, n_qubits=n_qubits)
        return psi_out, branches

    def two_step_recombined_event_norm(self, theta1: float, theta2: float) -> float:
        """Compute exact ||Pi_E |Psi>|| for Deutsch-Wallace two-step circuit.

        Prepares Ry(theta1)|0> on q0, applies controlled-Ry(theta2) from q0=|1> to q1.
        Event E = {|00>, |10>} (second step outcome is 0, or first step outcome is 0).
        Wait: |00> has q0=0, |10> has q0=1, q1=0 -> corresponds to event '0 in step 1 OR 0 in step 2'.
        """
        psi = basis_state((0, 0))
        psi = apply_single_qubit_gate(psi, ry(theta1), target=0, n_qubits=2)
        # Controlled-Ry(theta2) with control q0=1 -> target q1
        c_ry = torch.eye(4, dtype=DTYPE)
        c_ry[2:, 2:] = ry(theta2)
        psi = c_ry @ psi
        # Event E = {|00>, |10>} (index 0 and index 2)
        norm_sq = float((abs(psi[0]) ** 2 + abs(psi[2]) ** 2).item())
        return math.sqrt(max(0.0, min(1.0, norm_sq)))
