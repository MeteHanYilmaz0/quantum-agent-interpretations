"""Glass-box differentiable quantum tensor kernel (1-12 qubits, big-endian).

CRITICAL ZERO-CIRCULARITY INVARIANT:
This module contains NO random number generation, NO stochastic sampling,
and NO implicit Born-rule measurement collapse.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import torch
from torch import Tensor

DTYPE = torch.complex128
REAL_DTYPE = torch.float64


def ket_zero() -> Tensor:
    return torch.tensor([1.0 + 0.0j, 0.0 + 0.0j], dtype=DTYPE)


def ket_one() -> Tensor:
    return torch.tensor([0.0 + 0.0j, 1.0 + 0.0j], dtype=DTYPE)


def basis_state(bits: Sequence[int]) -> Tensor:
    """Create big-endian computational basis state |b_0 b_1 ... b_{n-1}>."""
    n = len(bits)
    if n < 1 or n > 12:
        raise ValueError(f"n_qubits must be in [1, 12], got {n}")
    idx = 0
    for b in bits:
        if b not in (0, 1):
            raise ValueError(f"Basis bit must be 0 or 1, got {b}")
        idx = (idx << 1) | b
    psi = torch.zeros(1 << n, dtype=DTYPE)
    psi[idx] = 1.0 + 0.0j
    return psi


def identity() -> Tensor:
    return torch.eye(2, dtype=DTYPE)


def pauli_x() -> Tensor:
    return torch.tensor([[0.0, 1.0], [1.0, 0.0]], dtype=DTYPE)


def pauli_y() -> Tensor:
    return torch.tensor([[0.0, -1.0j], [1.0j, 0.0]], dtype=DTYPE)


def pauli_z() -> Tensor:
    return torch.tensor([[1.0, 0.0], [0.0, -1.0]], dtype=DTYPE)


def hadamard() -> Tensor:
    s = 1.0 / math.sqrt(2.0)
    return torch.tensor([[s, s], [s, -s]], dtype=DTYPE)


def _to_angle_tensor(theta: float | Tensor) -> Tensor:
    if isinstance(theta, Tensor):
        return theta.to(dtype=REAL_DTYPE)
    return torch.tensor(float(theta), dtype=REAL_DTYPE)


def rx(theta: float | Tensor) -> Tensor:
    t = _to_angle_tensor(theta) / 2.0
    c = torch.cos(t).to(DTYPE)
    s = (-1.0j * torch.sin(t)).to(DTYPE)
    return torch.stack([torch.stack([c, s]), torch.stack([s, c])])


def ry(theta: float | Tensor) -> Tensor:
    t = _to_angle_tensor(theta) / 2.0
    c = torch.cos(t).to(DTYPE)
    s = torch.sin(t).to(DTYPE)
    return torch.stack([torch.stack([c, -s]), torch.stack([s, c])])


def rz(theta: float | Tensor) -> Tensor:
    t = _to_angle_tensor(theta) / 2.0
    p0 = torch.exp(-1.0j * t).to(DTYPE)
    p1 = torch.exp(1.0j * t).to(DTYPE)
    z = torch.tensor(0.0 + 0.0j, dtype=DTYPE)
    return torch.stack([torch.stack([p0, z]), torch.stack([z, p1])])


def bloch_operator(n_vec: Tensor | Sequence[float]) -> Tensor:
    """Return n_x X + n_y Y + n_z Z as a 2x2 Hermitian operator."""
    if not isinstance(n_vec, Tensor):
        n_vec = torch.tensor(n_vec, dtype=REAL_DTYPE)
    else:
        n_vec = n_vec.to(dtype=REAL_DTYPE)
    norm = torch.linalg.norm(n_vec)
    if norm > 0:
        n_vec = n_vec / norm
    return (
        n_vec[0].to(DTYPE) * pauli_x()
        + n_vec[1].to(DTYPE) * pauli_y()
        + n_vec[2].to(DTYPE) * pauli_z()
    )


def apply_single_qubit_gate(
    psi: Tensor, gate: Tensor, target: int, n_qubits: int
) -> Tensor:
    """Apply a 2x2 gate to `target` qubit on 1D or batched (B, 2**n) statevector."""
    if target < 0 or target >= n_qubits:
        raise ValueError(f"target {target} out of range for {n_qubits} qubits")
    gate = gate.to(dtype=DTYPE)
    is_1d = psi.ndim == 1
    state = psi.unsqueeze(0) if is_1d else psi
    batch = state.shape[0]
    view = state.reshape([batch] + [2] * n_qubits)
    axis = target + 1
    perm = [0, axis] + [i for i in range(1, n_qubits + 1) if i != axis]
    inv_perm = [0] * (n_qubits + 1)
    for pos, p in enumerate(perm):
        inv_perm[p] = pos
    permuted = view.permute(perm).reshape(batch, 2, -1)
    updated = torch.einsum("ij,bjk->bik", gate, permuted)
    restored = updated.reshape([batch, 2] + [2] * (n_qubits - 1)).permute(inv_perm)
    out = restored.reshape(batch, 1 << n_qubits)
    return out.squeeze(0) if is_1d else out


def apply_two_qubit_gate(
    psi: Tensor, gate_4x4: Tensor, q1: int, q2: int, n_qubits: int
) -> Tensor:
    """Apply a 4x4 gate to qubits (q1, q2) on 1D or batched statevector."""
    if q1 == q2:
        raise ValueError("q1 and q2 must be distinct")
    if not (0 <= q1 < n_qubits and 0 <= q2 < n_qubits):
        raise ValueError(f"Qubits ({q1}, {q2}) out of range for {n_qubits} qubits")
    gate_4x4 = gate_4x4.to(dtype=DTYPE)
    is_1d = psi.ndim == 1
    state = psi.unsqueeze(0) if is_1d else psi
    batch = state.shape[0]
    view = state.reshape([batch] + [2] * n_qubits)
    a1, a2 = q1 + 1, q2 + 1
    others = [i for i in range(1, n_qubits + 1) if i not in (a1, a2)]
    perm = [0, a1, a2] + others
    inv_perm = [0] * (n_qubits + 1)
    for pos, p in enumerate(perm):
        inv_perm[p] = pos
    permuted = view.permute(perm).reshape(batch, 4, -1)
    updated = torch.einsum("ij,bjk->bik", gate_4x4, permuted)
    restored = updated.reshape([batch, 2, 2] + [2] * (n_qubits - 2)).permute(inv_perm)
    out = restored.reshape(batch, 1 << n_qubits)
    return out.squeeze(0) if is_1d else out


def apply_controlled_single_gate(
    psi: Tensor, gate: Tensor, control: int, target: int, n_qubits: int
) -> Tensor:
    """Apply controlled-U with `control`=|1> triggering `gate` on `target`."""
    gate = gate.to(dtype=DTYPE)
    c_gate = torch.eye(4, dtype=DTYPE)
    c_gate[2:, 2:] = gate
    return apply_two_qubit_gate(psi, c_gate, control, target, n_qubits)


def apply_cnot(psi: Tensor, control: int, target: int, n_qubits: int) -> Tensor:
    return apply_controlled_single_gate(psi, pauli_x(), control, target, n_qubits)


def apply_unitary(psi: Tensor, U: Tensor) -> Tensor:
    """Apply a full (2**n, 2**n) unitary matrix to 1D or batched statevector."""
    U = U.to(dtype=DTYPE)
    if psi.ndim == 1:
        return U @ psi
    return psi @ U.T


def density_matrix(psi: Tensor) -> Tensor:
    """Compute pure-state density matrix |psi><psi|."""
    psi = psi.to(dtype=DTYPE)
    return torch.outer(psi, psi.conj())


def partial_trace(
    rho: Tensor, keep_qubits: Sequence[int], n_qubits: int
) -> Tensor:
    """Trace out all qubits not in `keep_qubits` and return reduced density matrix."""
    keep = list(keep_qubits)
    if len(keep) != len(set(keep)):
        raise ValueError("keep_qubits must not contain duplicates")
    if any(q < 0 or q >= n_qubits for q in keep):
        raise ValueError(f"keep_qubits {keep} out of range for {n_qubits} qubits")
    if len(keep) == 0:
        return torch.trace(rho).reshape(1, 1)

    trace_out = [q for q in range(n_qubits) if q not in keep]
    rho_tensor = rho.reshape([2] * (2 * n_qubits))
    # Permute so kept ket, kept bra, traced ket, traced bra
    ket_keep = keep
    bra_keep = [q + n_qubits for q in keep]
    ket_tr = trace_out
    bra_tr = [q + n_qubits for q in trace_out]
    perm = ket_keep + bra_keep + ket_tr + bra_tr
    k = len(keep)
    t = len(trace_out)
    permuted = rho_tensor.permute(perm).reshape(1 << k, 1 << k, 1 << t, 1 << t)
    if t == 0:
        return permuted.squeeze(-1).squeeze(-1)
    return torch.einsum("ijmm->ij", permuted)


def von_neumann_entropy(rho: Tensor, eps: float = 1e-12) -> Tensor:
    """Compute S(rho) = -Tr(rho log2 rho) in bits."""
    hermitian = 0.5 * (rho + rho.conj().T)
    eigvals = torch.linalg.eigvalsh(hermitian).real
    eigvals = torch.clamp(eigvals, min=0.0)
    mask = eigvals > eps
    pos = eigvals[mask]
    if pos.numel() == 0:
        return torch.tensor(0.0, dtype=REAL_DTYPE)
    return -torch.sum(pos * torch.log2(pos))


def mutual_information(
    rho: Tensor,
    qubits_a: Sequence[int],
    qubits_b: Sequence[int],
    n_qubits: int,
) -> Tensor:
    """Compute quantum mutual information I(A:B) = S(A) + S(B) - S(AB) in bits."""
    if not qubits_a or not qubits_b:
        return torch.tensor(0.0, dtype=REAL_DTYPE)
    if set(qubits_a) & set(qubits_b):
        raise ValueError("qubits_a and qubits_b must be disjoint")
    rho_a = partial_trace(rho, qubits_a, n_qubits)
    rho_b = partial_trace(rho, qubits_b, n_qubits)
    rho_ab = partial_trace(rho, list(qubits_a) + list(qubits_b), n_qubits)
    return (
        von_neumann_entropy(rho_a)
        + von_neumann_entropy(rho_b)
        - von_neumann_entropy(rho_ab)
    )


def bloch_vector(rho_single: Tensor) -> Tensor:
    """Return [Tr(rho X), Tr(rho Y), Tr(rho Z)] as float64 tensor."""
    x = torch.trace(rho_single @ pauli_x()).real
    y = torch.trace(rho_single @ pauli_y()).real
    z = torch.trace(rho_single @ pauli_z()).real
    return torch.stack([x, y, z]).to(dtype=REAL_DTYPE)


@dataclass
class BranchNode:
    """An orthogonal Everett branch indexed by an agent's memory basis bits."""

    memory_bits: tuple[int, ...]
    unnormalized_rest_state: Tensor
    branch_norm: float
    is_active: bool


def branch_decompose(
    psi: Tensor,
    agent_qubits: Sequence[int],
    n_qubits: int,
    tol: float = 1e-10,
) -> list[BranchNode]:
    """Decompose global state |psi> into orthogonal branches on `agent_qubits`."""
    aq = list(agent_qubits)
    if not aq:
        raise ValueError("agent_qubits must be non-empty")
    rest = [q for q in range(n_qubits) if q not in aq]
    view = psi.reshape([2] * n_qubits)
    perm = aq + rest
    reordered = view.permute(perm).reshape(1 << len(aq), 1 << len(rest))
    branches: list[BranchNode] = []
    k = len(aq)
    for idx in range(1 << k):
        bits = tuple((idx >> (k - 1 - b)) & 1 for b in range(k))
        slice_vec = reordered[idx]
        norm = float(torch.linalg.norm(slice_vec).item())
        branches.append(
            BranchNode(
                memory_bits=bits,
                unnormalized_rest_state=slice_vec,
                branch_norm=norm,
                is_active=norm > tol,
            )
        )
    return branches


def active_branches(
    psi: Tensor,
    agent_qubits: Sequence[int],
    n_qubits: int,
    tol: float = 1e-10,
) -> list[BranchNode]:
    """Return only branches with non-negligible norm (> tol)."""
    return [b for b in branch_decompose(psi, agent_qubits, n_qubits, tol) if b.is_active]
