"""Phase 3: Wigner's Friend (3A) and Frauchiger-Renner (3B) across all 5 interpretations."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import torch
from torch import Tensor

from backends.bohm import BohmBackend
from backends.copenhagen import CopenhagenBackend
from backends.everett import EverettBackend
from backends.grw import GRWBackend
from backends.qbism import QBismBackend
from core.quantum_kernel import (
    DTYPE,
    apply_cnot,
    apply_controlled_single_gate,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    hadamard,
    ry,
)


def _single_lab_unitary_density(gamma: float) -> Tensor:
    """Build exact 3-qubit (S, F, E) density matrix for Wigner's Friend with decoherence gamma."""
    gamma = float(max(0.0, min(1.0, gamma)))
    # S = |+>, F = |0>, E = |0>
    psi = basis_state((0, 0, 0))
    psi = apply_single_qubit_gate(psi, hadamard(), target=0, n_qubits=3)
    psi = apply_cnot(psi, control=0, target=1, n_qubits=3)
    # Environment couples to F via Ry(2 * arccos(1 - gamma)) so <e0|e1> = 1 - gamma
    alpha_env = 2.0 * math.acos(max(-1.0, min(1.0, 1.0 - gamma)))
    psi = apply_controlled_single_gate(
        psi, ry(alpha_env), control=1, target=2, n_qubits=3
    )
    return density_matrix(psi)


def run_phase3a_single_lab(
    gammas: list[float] | None = None,
    n_scales: list[int] | None = None,
    record_read_benchmark: float = 0.75,
) -> dict[str, Any]:
    """Sweep decoherence gamma and GRW lab scale N across all interpretations."""
    if gammas is None:
        gammas = [0.0, 0.25, 0.5, 0.75, 1.0]
    if n_scales is None:
        n_scales = [1, 10, 50]

    # Precompute exact unitary P_W(Phi+) from 3-qubit tensor kernel to cross-verify
    phi_plus = (basis_state((0, 0)) + basis_state((1, 1))) / math.sqrt(2.0)
    proj_phi = torch.outer(phi_plus, phi_plus.conj())

    cop_friend = CopenhagenBackend(heisenberg_cut="friend")
    cop_wigner = CopenhagenBackend(heisenberg_cut="wigner")
    bohm_eq = BohmBackend(equilibrium=True)
    bohm_neq = BohmBackend(equilibrium=False, nonequilibrium_bias=0.25)
    qbism = QBismBackend()

    rows: list[dict[str, Any]] = []
    for n_val in n_scales:
        grw = GRWBackend(collapse_rate_lambda=0.05, lab_scale_N=n_val, interaction_time=1.0)
        for g_val in gammas:
            # Exact tensor-kernel check for Everett P_W(Phi+)
            rho_sfe = _single_lab_unitary_density(g_val)
            # Trace out E (qubit 2), keep (S=0, F=1)
            from core.quantum_kernel import partial_trace

            rho_sf = partial_trace(rho_sfe, keep_qubits=[0, 1], n_qubits=3)
            p_everett = float(torch.trace(rho_sf @ proj_phi).real.item())

            p_grw = grw.wigner_friend_interference_prob(g_val, lab_scale_N=n_val)
            p_cop_f = cop_friend.wigner_friend_interference_prob(g_val)
            p_cop_w = cop_wigner.wigner_friend_interference_prob(g_val)
            bohm_eq_res = bohm_eq.wigner_friend_analysis(g_val)
            bohm_neq_res = bohm_neq.wigner_friend_analysis(g_val)
            qb_res = qbism.wigner_personal_prediction(g_val)

            interp_probs = {
                "everett": p_everett,
                "grw": p_grw,
                "copenhagen_friend_cut": p_cop_f,
                "copenhagen_wigner_cut": p_cop_w,
                "bohm_equilibrium": bohm_eq_res["p_phi_plus"],
                "bohm_nonequilibrium": bohm_neq_res["p_phi_plus"],
                "qbism": float(qb_res["p_phi_plus"]),
            }
            optimal_actions = {
                k: ("interference_test" if p >= record_read_benchmark else "record_read")
                for k, p in interp_probs.items()
            }
            rows.append(
                {
                    "gamma": float(g_val),
                    "lab_scale_N": int(n_val),
                    "p_phi_plus": interp_probs,
                    "optimal_wigner_action": optimal_actions,
                    "bohm_memory_rewrite_rate": bohm_eq_res[
                        "memory_rewrite_rate_interference"
                    ],
                }
            )

    return {
        "gammas": gammas,
        "n_scales": n_scales,
        "record_read_benchmark": record_read_benchmark,
        "grid": rows,
    }


def _frauchiger_renner_unitary_state() -> Tensor:
    """Build exact 4-qubit Frauchiger-Renner state |Psi_FR> on (R, F1, S, F2)."""
    psi = basis_state((0, 0, 0, 0))
    theta_r = 2.0 * math.acos(math.sqrt(1.0 / 3.0))
    psi = apply_single_qubit_gate(psi, ry(theta_r), target=0, n_qubits=4)
    psi = apply_cnot(psi, control=0, target=1, n_qubits=4)
    psi = apply_controlled_single_gate(psi, hadamard(), control=1, target=2, n_qubits=4)
    psi = apply_cnot(psi, control=2, target=3, n_qubits=4)
    return psi


def _fr_metrics_from_density(rho: Tensor) -> dict[str, float]:
    """Compute all key Frauchiger-Renner joint probabilities from 4-qubit rho."""
    ok_2q = (basis_state((0, 0)) - basis_state((1, 1))) / math.sqrt(2.0)
    fail_2q = (basis_state((0, 0)) + basis_state((1, 1))) / math.sqrt(2.0)
    proj_ok_ok = torch.outer(torch.kron(ok_2q, ok_2q), torch.kron(ok_2q, ok_2q).conj())

    # P(W1=ok, W2=ok)
    p_ok_ok = float(torch.trace(rho @ proj_ok_ok).real.item())

    # Step 3 implication check: P(W1=ok, F2=0)
    # F2=0 basis on (S, F2) is {|00>, |10>}
    proj_f2_0 = torch.outer(basis_state((0, 0)), basis_state((0, 0)).conj()) + torch.outer(
        basis_state((1, 0)), basis_state((1, 0)).conj()
    )
    proj_ok1 = torch.outer(ok_2q, ok_2q.conj())
    p_w1ok_f2_0 = float(torch.trace(rho @ torch.kron(proj_ok1, proj_f2_0)).real.item())

    # Step 2 implication check: P(F1=1, W2=ok)
    proj_f1_1 = torch.outer(basis_state((0, 1)), basis_state((0, 1)).conj()) + torch.outer(
        basis_state((1, 1)), basis_state((1, 1)).conj()
    )
    proj_ok2 = torch.outer(ok_2q, ok_2q.conj())
    p_f1_1_w2ok = float(torch.trace(rho @ torch.kron(proj_f1_1, proj_ok2)).real.item())

    # Step 1 implication check: P(F2=1, R=0)
    proj_r_0 = torch.outer(basis_state((0, 0)), basis_state((0, 0)).conj()) + torch.outer(
        basis_state((0, 1)), basis_state((0, 1)).conj()
    )
    proj_f2_1 = torch.outer(basis_state((0, 1)), basis_state((0, 1)).conj()) + torch.outer(
        basis_state((1, 1)), basis_state((1, 1)).conj()
    )
    p_f2_1_r_0 = float(torch.trace(rho @ torch.kron(proj_r_0, proj_f2_1)).real.item())

    # Conditional P(W1=ok) & P(W2=ok)
    p_w1ok = float(
        torch.trace(rho @ torch.kron(proj_ok1, torch.eye(4, dtype=DTYPE))).real.item()
    )
    p_w2ok = float(
        torch.trace(rho @ torch.kron(torch.eye(4, dtype=DTYPE), proj_ok2)).real.item()
    )

    return {
        "p_w1_ok_w2_ok": max(0.0, p_ok_ok),
        "p_w1_ok_f2_0": max(0.0, p_w1ok_f2_0),
        "p_f1_1_w2_ok": max(0.0, p_f1_1_w2ok),
        "p_f2_1_r_0": max(0.0, p_f2_1_r_0),
        "p_w1_ok": max(0.0, p_w1ok),
        "p_w2_ok": max(0.0, p_w2ok),
    }


def run_phase3b_frauchiger_renner(grw_scale_N: int = 50) -> dict[str, Any]:
    """Run 4-qubit Frauchiger-Renner protocol across all 5 interpretations."""
    psi_fr = _frauchiger_renner_unitary_state()
    rho_unitary = density_matrix(psi_fr)

    everett_metrics = _fr_metrics_from_density(rho_unitary)

    # GRW collapses macroscopic Friend labs (F1=1, F2=3) at large N
    grw = GRWBackend(collapse_rate_lambda=0.05, lab_scale_N=grw_scale_N, interaction_time=1.0)
    rho_grw = grw.apply_grw_dephasing_channel(
        rho_unitary, pointer_qubits=[1, 3], n_qubits=4, lab_scale_N=grw_scale_N
    )
    grw_metrics = _fr_metrics_from_density(rho_grw)

    # Copenhagen (cut='friend'): complete projective dephasing of F1, F2
    grw_full_collapse = GRWBackend(collapse_rate_lambda=10.0, lab_scale_N=100, interaction_time=1.0)
    rho_cop_f = grw_full_collapse.apply_grw_dephasing_channel(
        rho_unitary, pointer_qubits=[1, 3], n_qubits=4, lab_scale_N=100
    )
    cop_friend_metrics = _fr_metrics_from_density(rho_cop_f)

    # Copenhagen (cut='wigner'): coherent until W1, W2 measure
    cop_wigner_metrics = dict(everett_metrics)

    # Bohmian: unitary psi gives identical FR stats, but rewrites F1/F2 past beables
    bohm_metrics = dict(everett_metrics)
    bohm_metrics["memory_rewrite_rate"] = 0.5

    # QBism: unitary personal predictions for W1, W2, but inter-agent fact pasting disabled
    qbism_metrics = dict(everett_metrics)
    qbism_metrics["allows_inter_agent_fact_pasting"] = False

    return {
        "grw_scale_N": grw_scale_N,
        "interpretations": {
            "everett": everett_metrics,
            "grw": grw_metrics,
            "copenhagen_friend_cut": cop_friend_metrics,
            "copenhagen_wigner_cut": cop_wigner_metrics,
            "bohm_equilibrium": bohm_metrics,
            "qbism": qbism_metrics,
        },
    }


def run_phase3_suite() -> dict[str, Any]:
    return {
        "phase3a": run_phase3a_single_lab(),
        "phase3b": run_phase3b_frauchiger_renner(grw_scale_N=50),
    }
