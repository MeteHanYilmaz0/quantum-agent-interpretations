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

    def apply_qutrit_envariance_fine_graining(
        self, counts: tuple[int, int, int], m_total: int = 16
    ) -> tuple[Tensor, list[BranchNode]]:
        """Unitary Zurek-envariance micro-branching for a 3-outcome qutrit (d=3).

        System S=(q0,q1) encodes {|00>=0, |01>=1, |10>=2}; Memory M=(q2,q3) copies S;
        Environment E=(q4..) has dimension m_total.
        """
        if m_total <= 0 or (m_total & (m_total - 1)) != 0:
            raise ValueError("m_total must be a positive power of 2")
        k0, k1, k2 = (int(counts[0]), int(counts[1]), int(counts[2]))
        if k0 < 0 or k1 < 0 or k2 < 0 or (k0 + k1 + k2) != m_total:
            raise ValueError(f"counts {counts} must be non-negative and sum to {m_total}")

        n_env = int(math.log2(m_total))
        n_qubits = 4 + n_env

        # Prepare qutrit state on (q0, q1) via exact unitary statevector on 2 qubits
        qutrit = torch.zeros(4, dtype=DTYPE)
        qutrit[0] = math.sqrt(k0 / m_total)
        qutrit[1] = math.sqrt(k1 / m_total)
        qutrit[2] = math.sqrt(k2 / m_total)
        u_qutrit = _householder_from_e0(qutrit)

        psi = basis_state((0,) * n_qubits)
        # Apply u_qutrit on (q0, q1)
        psi_s = psi.reshape(4, -1)
        psi = (u_qutrit @ psi_s).reshape(-1)
        # Entangle memory M=(q2, q3) with S=(q0, q1)
        psi = apply_cnot(psi, control=0, target=2, n_qubits=n_qubits)
        psi = apply_cnot(psi, control=1, target=3, n_qubits=n_qubits)

        # Build 3 disjoint equal-amplitude environment unitaries
        offsets = [(0, k0), (k0, k0 + k1), (k0 + k1, m_total)]
        unitaries: list[Tensor] = []
        for start, end in offsets:
            size = end - start
            if size > 0:
                vec = torch.zeros(m_total, dtype=DTYPE)
                vec[start:end] = 1.0 / math.sqrt(size)
                unitaries.append(_householder_from_e0(vec))
            else:
                unitaries.append(torch.eye(m_total, dtype=DTYPE))

        # Reshape into (S=4, M=4, E=m_total) and apply controlled unitaries for S in {0, 1, 2}
        psi_view = psi.reshape(4, 4, m_total)
        out = psi_view.clone()
        for s_idx in range(3):
            out[s_idx] = psi_view[s_idx] @ unitaries[s_idx].T
        psi_out = out.reshape(-1)

        agent_qubits = list(range(2, n_qubits))
        branches = active_branches(psi_out, agent_qubits=agent_qubits, n_qubits=n_qubits)
        return psi_out, branches
