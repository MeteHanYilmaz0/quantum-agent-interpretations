"""Spectral pointer-state alignment and Quantum Darwinism mutual information analysis."""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np
import torch

from core.quantum_kernel import (
    DTYPE,
    apply_two_qubit_gate,
    basis_state,
    bloch_operator,
    density_matrix,
    mutual_information,
)


def extract_learned_pointer_axis(
    bloch_vectors_s: np.ndarray,
    latent_z: np.ndarray,
    n_true: np.ndarray,
) -> dict:
    """Fit post-hoc linear probe z ~ w . r_S + c to measure pointer-axis alignment."""
    r = np.asarray(bloch_vectors_s, dtype=np.float64)
    z = np.asarray(latent_z, dtype=np.float64).reshape(-1)
    n_t = np.asarray(n_true, dtype=np.float64)
    n_t = n_t / np.linalg.norm(n_t)

    # Check if latent collapsed to constant
    z_std = float(np.std(z))
    if z_std < 1e-6:
        return {
            "n_learned": [0.0, 0.0, 0.0],
            "axis_alignment": 0.0,
            "pointer_state_fidelity": 0.5,
            "latent_r2": 0.0,
            "latent_std": z_std,
        }

    A = np.column_stack([r, np.ones(len(r))])
    w_full, *_ = np.linalg.lstsq(A, z, rcond=None)
    w = w_full[:3]
    w_norm = float(np.linalg.norm(w))
    if w_norm < 1e-9:
        return {
            "n_learned": [0.0, 0.0, 0.0],
            "axis_alignment": 0.0,
            "pointer_state_fidelity": 0.5,
            "latent_r2": 0.0,
            "latent_std": z_std,
        }

    n_learned = w / w_norm
    alignment = float(abs(np.dot(n_learned, n_t)))
    # Align sign for display consistency
    if float(np.dot(n_learned, n_t)) < 0:
        n_learned = -n_learned
    fidelity = 0.5 * (1.0 + alignment)

    # R^2 of latent z predicting the true pointer coordinate (n_true . r)
    proj_true = r @ n_t
    A_1d = np.column_stack([z, np.ones_like(z)])
    coef, *_ = np.linalg.lstsq(A_1d, proj_true, rcond=None)
    pred = A_1d @ coef
    ss_res = float(np.sum((proj_true - pred) ** 2))
    ss_tot = float(np.sum((proj_true - np.mean(proj_true)) ** 2))
    r2 = float(1.0 - ss_res / ss_tot) if ss_tot > 1e-12 else 0.0

    return {
        "n_learned": n_learned.tolist(),
        "axis_alignment": alignment,
        "pointer_state_fidelity": fidelity,
        "latent_r2": max(0.0, r2),
        "latent_std": z_std,
    }


def compute_darwinism_curve(
    n_true: Sequence[float] | np.ndarray,
    g: float,
    k_env: int = 6,
) -> list[dict[str, float]]:
    """Compute exact quantum mutual information I(S : F_m) for fragment sizes m=0..k_env.

    Starts S in a state perpendicular to n_true so H(S_pointer) = 1.0 bit.
    """
    n_vec = np.asarray(n_true, dtype=np.float64)
    n_vec = n_vec / np.linalg.norm(n_vec)

    # Find an orthogonal vector on Bloch sphere for maximal superposition
    ref = np.array([0.0, 0.0, 1.0]) if abs(n_vec[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    perp = np.cross(n_vec, ref)
    perp = perp / np.linalg.norm(perp)
    # Build eigenstate of (perp . sigma) with eigenvalue +1
    op_perp = bloch_operator(perp)
    eigvals, eigvecs = torch.linalg.eigh(op_perp)
    psi_s = eigvecs[:, 1]  # +1 eigenstate

    n_qubits = 1 + k_env
    psi = psi_s
    for _ in range(k_env):
        psi = torch.kron(psi, basis_state((0,)))

    op_n = bloch_operator(n_vec)
    pauli_x = torch.tensor([[0.0, 1.0], [1.0, 0.0]], dtype=DTYPE)
    interaction = torch.kron(op_n, pauli_x)
    u_step = math.cos(g) * torch.eye(4, dtype=DTYPE) - 1.0j * math.sin(g) * interaction

    for k in range(1, k_env + 1):
        psi = apply_two_qubit_gate(psi, u_step, q1=0, q2=k, n_qubits=n_qubits)

    rho = density_matrix(psi)
    curve: list[dict[str, float]] = []
    for m in range(k_env + 1):
        if m == 0:
            mi = 0.0
        else:
            mi = float(
                mutual_information(
                    rho, qubits_a=[0], qubits_b=list(range(1, m + 1)), n_qubits=n_qubits
                ).item()
            )
        curve.append({"fragment_size": m, "mutual_info_bits": max(0.0, mi)})
    return curve
