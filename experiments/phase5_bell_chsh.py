"""Phase 5: Bell/CHSH Nonlocality Game, Classical LHV vs Tsirelson Learning, and GRW Scale Sweep."""

from __future__ import annotations

import itertools
import math
from typing import Any

import torch
from torch import Tensor

from backends.grw import GRWBackend
from core.quantum_kernel import (
    DTYPE,
    REAL_DTYPE,
    apply_cnot,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    hadamard,
    pauli_x,
    pauli_z,
)

TSIRELSON_S = 2.0 * math.sqrt(2.0)
TSIRELSON_P_WIN = 0.5 + math.sqrt(2.0) / 4.0


def build_phi_plus_density() -> Tensor:
    """Construct exact 2-qubit |Phi+> = (|00> + |11>)/sqrt(2) density matrix."""
    psi = basis_state((0, 0))
    psi = apply_single_qubit_gate(psi, hadamard(), target=0, n_qubits=2)
    psi = apply_cnot(psi, control=0, target=1, n_qubits=2)
    return density_matrix(psi)


def _xz_observable(theta: Tensor) -> Tensor:
    """Return cos(theta) Z + sin(theta) X as a differentiable 2x2 Hermitian tensor."""
    return torch.cos(theta).to(DTYPE) * pauli_z() + torch.sin(theta).to(DTYPE) * pauli_x()


def chsh_expectation_and_win(
    a0: float | Tensor,
    a1: float | Tensor,
    b0: float | Tensor,
    b1: float | Tensor,
    rho: Tensor,
) -> tuple[Tensor, Tensor]:
    """Compute differentiable CHSH parameter S and game win probability P_win.

    Observables lie in the XZ Bloch plane: O(theta) = cos(theta) Z + sin(theta) X.
    S = E(a0, b0) + E(a0, b1) + E(a1, b0) - E(a1, b1), P_win = 0.5 + S / 8.
    """
    t_a0 = a0 if isinstance(a0, Tensor) else torch.tensor(float(a0), dtype=REAL_DTYPE)
    t_a1 = a1 if isinstance(a1, Tensor) else torch.tensor(float(a1), dtype=REAL_DTYPE)
    t_b0 = b0 if isinstance(b0, Tensor) else torch.tensor(float(b0), dtype=REAL_DTYPE)
    t_b1 = b1 if isinstance(b1, Tensor) else torch.tensor(float(b1), dtype=REAL_DTYPE)

    oa0, oa1 = _xz_observable(t_a0), _xz_observable(t_a1)
    ob0, ob1 = _xz_observable(t_b0), _xz_observable(t_b1)

    e00 = torch.trace(rho @ torch.kron(oa0, ob0)).real
    e01 = torch.trace(rho @ torch.kron(oa0, ob1)).real
    e10 = torch.trace(rho @ torch.kron(oa1, ob0)).real
    e11 = torch.trace(rho @ torch.kron(oa1, ob1)).real

    s_val = e00 + e01 + e10 - e11
    p_win = 0.5 + s_val / 8.0
    return s_val, p_win


def exhaustive_classical_lhv() -> dict[str, Any]:
    """Evaluate all 16 deterministic local hidden-variable strategies (A0,A1,B0,B1 in {-1,+1})."""
    strategies: list[dict[str, Any]] = []
    max_s = -4.0
    for a0, a1, b0, b1 in itertools.product((-1, 1), repeat=4):
        s_val = float(a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1)
        p_win = 0.5 + s_val / 8.0
        strategies.append(
            {
                "A0": a0,
                "A1": a1,
                "B0": b0,
                "B1": b1,
                "S": s_val,
                "p_win": p_win,
            }
        )
        if s_val > max_s:
            max_s = s_val

    optimal = [st for st in strategies if abs(st["S"] - max_s) < 1e-12]
    return {
        "n_strategies": len(strategies),
        "max_S": float(max_s),
        "max_p_win": float(0.5 + max_s / 8.0),
        "n_optimal_strategies": len(optimal),
        "optimal_strategies": optimal,
        "all_strategies": strategies,
    }


def train_tsirelson_agents(
    rho: Tensor,
    seed: int = 42,
    n_steps: int = 250,
    lr: float = 0.05,
) -> dict[str, Any]:
    """Train Alice (a0, a1) and Bob (b0, b1) via PyTorch Adam to maximize CHSH S."""
    gen = torch.Generator().manual_seed(int(seed))
    # Initialize in (-pi, pi) avoiding the symmetric zero-gradient saddle
    init_angles = (torch.rand(4, generator=gen, dtype=REAL_DTYPE) * 2.0 - 1.0) * math.pi
    a0 = init_angles[0].clone().detach().requires_grad_(True)
    a1 = init_angles[1].clone().detach().requires_grad_(True)
    b0 = init_angles[2].clone().detach().requires_grad_(True)
    b1 = init_angles[3].clone().detach().requires_grad_(True)

    optimizer = torch.optim.Adam([a0, a1, b0, b1], lr=lr)
    history: list[dict[str, float]] = []

    for step in range(n_steps):
        optimizer.zero_grad()
        s_val, p_win = chsh_expectation_and_win(a0, a1, b0, b1, rho)
        loss = -s_val
        loss.backward()
        optimizer.step()

        if step % 25 == 0 or step == n_steps - 1:
            history.append(
                {
                    "step": step,
                    "S": float(s_val.item()),
                    "p_win": float(p_win.item()),
                }
            )

    with torch.no_grad():
        final_s, final_p = chsh_expectation_and_win(a0, a1, b0, b1, rho)

    return {
        "S": float(final_s.item()),
        "p_win": float(final_p.item()),
        "angles": {
            "a0": float(a0.item()),
            "a1": float(a1.item()),
            "b0": float(b0.item()),
            "b1": float(b1.item()),
        },
        "tsirelson_bound": TSIRELSON_S,
        "tsirelson_p_win": TSIRELSON_P_WIN,
        "n_steps": n_steps,
        "seed": int(seed),
        "history": history,
    }


def grw_werner_state(rho_bell: Tensor, p_surv: float) -> Tensor:
    """Return GRW isotropic mixture p_surv * rho_bell + (1 - p_surv) * I/4."""
    eye4 = torch.eye(4, dtype=DTYPE) / 4.0
    return float(p_surv) * rho_bell + (1.0 - float(p_surv)) * eye4


def evaluate_grw_bell_point(
    rho_bell: Tensor,
    a0: float,
    a1: float,
    b0: float,
    b1: float,
    lab_scale_N: int,
    collapse_rate_lambda: float = 0.05,
    interaction_time: float = 1.0,
) -> dict[str, Any]:
    """Evaluate CHSH S and P_win under GRW spontaneous collapse at scale N."""
    grw = GRWBackend(
        collapse_rate_lambda=collapse_rate_lambda,
        lab_scale_N=lab_scale_N,
        interaction_time=interaction_time,
    )
    p_surv = grw.survival_probability(lab_scale_N)
    rho_grw = grw_werner_state(rho_bell, p_surv)
    with torch.no_grad():
        s_val, p_win = chsh_expectation_and_win(a0, a1, b0, b1, rho_grw)
    s_f = float(s_val.item())
    return {
        "N": int(lab_scale_N),
        "p_surv": float(p_surv),
        "S": s_f,
        "p_win": float(p_win.item()),
        "violates_bell": s_f > 2.0 + 1e-9,
    }


def run_phase5_suite(seed: int = 42) -> dict[str, Any]:
    """Run full Phase 5 Bell/CHSH suite across LHV, Tsirelson learning, and GRW N sweep."""
    rho_bell = build_phi_plus_density()
    lhv = exhaustive_classical_lhv()
    learned = train_tsirelson_agents(rho_bell, seed=seed)
    ang = learned["angles"]

    lam, tau = 0.05, 1.0
    n_bell_crit = math.log(2.0) / (2.0 * lam * tau)
    n_values = [0, 2, 5, 7, 10, 20, 40]
    grw_sweep = [
        evaluate_grw_bell_point(
            rho_bell, ang["a0"], ang["a1"], ang["b0"], ang["b1"], n_val, lam, tau
        )
        for n_val in n_values
    ]

    grw_n1 = evaluate_grw_bell_point(
        rho_bell, ang["a0"], ang["a1"], ang["b0"], ang["b1"], 1, lam, tau
    )
    grw_n10 = next(r for r in grw_sweep if r["N"] == 10)

    interpretations = {
        "classical_lhv": {
            "S": lhv["max_S"],
            "p_win": lhv["max_p_win"],
            "violates_bell": False,
        },
        "bohm": {
            "S": learned["S"],
            "p_win": learned["p_win"],
            "violates_bell": learned["S"] > 2.0,
        },
        "everett": {
            "S": learned["S"],
            "p_win": learned["p_win"],
            "violates_bell": learned["S"] > 2.0,
        },
        "copenhagen": {
            "S": learned["S"],
            "p_win": learned["p_win"],
            "violates_bell": learned["S"] > 2.0,
        },
        "qbism": {
            "S": learned["S"],
            "p_win": learned["p_win"],
            "violates_bell": learned["S"] > 2.0,
        },
        "grw": {
            "S": grw_n10["S"],
            "p_win": grw_n10["p_win"],
            "p_surv": grw_n10["p_surv"],
            "lab_scale_N": 10,
            "S_at_N1": grw_n1["S"],
            "violates_bell": grw_n1["violates_bell"],
            "macroscopic_violates_bell": grw_n10["violates_bell"],
        },
    }

    return {
        "seed": int(seed),
        "classical_lhv": lhv,
        "quantum_learned": learned,
        "grw_sweep": grw_sweep,
        "grw_critical_N_bell": float(n_bell_crit),
        "interpretations": interpretations,
    }


def run_phase5_custom(grw_scale_N: int = 1, seed: int = 42) -> dict[str, Any]:
    """Run Phase 5 for a custom GRW scale N and random seed."""
    rho_bell = build_phi_plus_density()
    lhv = exhaustive_classical_lhv()
    learned = train_tsirelson_agents(rho_bell, seed=seed)
    ang = learned["angles"]

    lam, tau = 0.05, 1.0
    n_bell_crit = math.log(2.0) / (2.0 * lam * tau)
    grw_point = evaluate_grw_bell_point(
        rho_bell, ang["a0"], ang["a1"], ang["b0"], ang["b1"], int(grw_scale_N), lam, tau
    )
    grw_sweep = [
        evaluate_grw_bell_point(
            rho_bell, ang["a0"], ang["a1"], ang["b0"], ang["b1"], n_val, lam, tau
        )
        for n_val in [0, 2, 5, 7, 10, 20, 40]
    ]

    return {
        "seed": int(seed),
        "grw_scale_N": int(grw_scale_N),
        "classical_lhv": {
            "max_S": lhv["max_S"],
            "max_p_win": lhv["max_p_win"],
        },
        "quantum_learned": learned,
        "grw_custom": grw_point,
        "grw_sweep": grw_sweep,
        "grw_critical_N_bell": float(n_bell_crit),
    }
