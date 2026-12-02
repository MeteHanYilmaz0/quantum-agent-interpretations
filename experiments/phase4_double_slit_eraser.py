"""Phase 4: Double-Slit Complementarity, Delayed-Choice Quantum Eraser, GRW, Copenhagen & Bohm."""

from __future__ import annotations

import math
from typing import Any

import torch
from torch import Tensor

from backends.bohm import BohmBackend
from backends.grw import GRWBackend
from core.quantum_kernel import (
    DTYPE,
    apply_controlled_single_gate,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    hadamard,
    partial_trace,
    ry,
)


def build_interferometer_density(detector_overlap: float) -> Tensor:
    """Build 2-qubit (S=0, D=1) interferometer state with <d0|d1> = detector_overlap."""
    c = max(0.0, min(1.0, float(detector_overlap)))
    psi = basis_state((0, 0))
    psi = apply_single_qubit_gate(psi, hadamard(), target=0, n_qubits=2)
    alpha = 2.0 * math.acos(c)
    psi = apply_controlled_single_gate(psi, ry(alpha), control=0, target=1, n_qubits=2)
    return density_matrix(psi)


def englert_metrics_from_density(rho_sd: Tensor) -> dict[str, float]:
    """Compute V_bare and which-way distinguishability D from 2-qubit rho_SD."""
    rho_s = partial_trace(rho_sd, keep_qubits=[0], n_qubits=2)
    v_bare = float(2.0 * torch.abs(rho_s[0, 1]).item())

    # Conditional detector states given S=0 and S=1 (each has prob 0.5)
    rho_d0 = 2.0 * rho_sd[:2, :2]
    rho_d1 = 2.0 * rho_sd[2:, 2:]
    diff = 0.5 * (rho_d0 - rho_d1)
    eigvals = torch.linalg.eigvalsh(0.5 * (diff + diff.conj().T)).real
    d_val = float(torch.sum(torch.abs(eigvals)).item())

    return {
        "V_bare": v_bare,
        "D": d_val,
        "V2_plus_D2": v_bare * v_bare + d_val * d_val,
    }


def _condition_on_detector_ket(rho_sd: Tensor, ket_d: Tensor) -> tuple[float, Tensor, float]:
    """Project D onto |ket_d><ket_d| and return (prob, rho_S_cond, visibility)."""
    proj_d = torch.outer(ket_d, ket_d.conj())
    full_proj = torch.kron(torch.eye(2, dtype=DTYPE), proj_d)
    unnorm = full_proj @ rho_sd @ full_proj
    prob = float(torch.trace(unnorm).real.item())
    rho_s_unnorm = partial_trace(unnorm, keep_qubits=[0], n_qubits=2)
    if prob > 1e-12:
        rho_s_cond = rho_s_unnorm / prob
    else:
        rho_s_cond = 0.5 * torch.eye(2, dtype=DTYPE)
    vis = float(2.0 * torch.abs(rho_s_cond[0, 1]).item())
    return prob, rho_s_cond, vis


def run_phase4_suite() -> dict[str, Any]:
    """Run full Phase 4 suite: Englert sweep, delayed-choice eraser, GRW, Copenhagen, Bohm."""
    # 1. Englert complementarity sweep
    overlaps = [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]
    englert_sweep: list[dict[str, float]] = []
    for c in overlaps:
        rho_sd = build_interferometer_density(c)
        metrics = englert_metrics_from_density(rho_sd)
        englert_sweep.append({"detector_overlap": c, **metrics})

    # 2. Delayed-choice quantum eraser (at c=0, full which-way entanglement)
    rho_ww = build_interferometer_density(0.0)
    rho_s_bare = partial_trace(rho_ww, keep_qubits=[0], n_qubits=2)
    ket_plus = (basis_state((0,)) + basis_state((1,))) / math.sqrt(2.0)
    ket_minus = (basis_state((0,)) - basis_state((1,))) / math.sqrt(2.0)

    p_plus, rho_s_plus, v_plus = _condition_on_detector_ket(rho_ww, ket_plus)
    p_minus, rho_s_minus, v_minus = _condition_on_detector_ket(rho_ww, ket_minus)

    # Zero retrocausal signaling check: P(+) rho_{S|+} + P(-) rho_{S|-} == rho_S_bare
    rho_s_recombined = p_plus * rho_s_plus + p_minus * rho_s_minus
    diff_sig = rho_s_recombined - rho_s_bare
    sig_eig = torch.linalg.eigvalsh(0.5 * (diff_sig + diff_sig.conj().T)).real
    signaling_trace_dist = float(0.5 * torch.sum(torch.abs(sig_eig)).item())
    total_recombined_vis = float(2.0 * torch.abs(rho_s_recombined[0, 1]).item())

    delayed_choice_eraser = {
        "bare_visibility": float(2.0 * torch.abs(rho_s_bare[0, 1]).item()),
        "eraser_plus": {
            "probability": p_plus,
            "V_erased": v_plus,
            "phase_shift": 0.0,
        },
        "eraser_minus": {
            "probability": p_minus,
            "V_erased": v_minus,
            "phase_shift": math.pi,
        },
        "total_recombined_visibility": total_recombined_vis,
        "signaling_trace_distance": signaling_trace_dist,
        "zero_retrocausal_signaling": signaling_trace_dist < 1e-12,
    }

    # 3. GRW scale N sweep breaking eraser: V_erased(N) = exp(-lambda * N * tau)
    lam, tau = 0.05, 1.0
    n_values = [0, 1, 5, 10, 14, 20, 40, 80]
    grw_sweep: list[dict[str, float]] = []
    for n_val in n_values:
        grw = GRWBackend(collapse_rate_lambda=lam, lab_scale_N=n_val, interaction_time=tau)
        rho_grw = grw.apply_grw_dephasing_channel(
            rho_ww, pointer_qubits=[1], n_qubits=2, lab_scale_N=n_val
        )
        _, _, v_erased_n = _condition_on_detector_ket(rho_grw, ket_plus)
        v_analytic = math.exp(-lam * n_val * tau)
        grw_sweep.append(
            {
                "N": int(n_val),
                "p_surv": grw.survival_probability(n_val),
                "V_erased": v_erased_n,
                "V_analytic": v_analytic,
            }
        )

    # 4. Copenhagen cut='detector' vs cut='screen'
    # Detector cut collapses D in {|0>, |1>} before eraser projection
    rho_cop_det = 0.5 * density_matrix(basis_state((0, 0))) + 0.5 * density_matrix(
        basis_state((1, 1))
    )
    _, _, v_cop_det = _condition_on_detector_ket(rho_cop_det, ket_plus)
    copenhagen_cuts = {
        "cut_detector": {"V_erased": v_cop_det},
        "cut_screen": {"V_erased": v_plus},
    }

    # 5. Bohmian double-slit trajectories across 4 modes
    bohm = BohmBackend(equilibrium=True)
    bohm_modes = {
        "no_detector": bohm.simulate_double_slit_trajectories(
            detector_overlap=1.0, phase_shift=0.0
        ),
        "which_way": bohm.simulate_double_slit_trajectories(
            detector_overlap=0.0, phase_shift=0.0
        ),
        "eraser_plus": bohm.simulate_double_slit_trajectories(
            detector_overlap=1.0, phase_shift=0.0
        ),
        "eraser_minus": bohm.simulate_double_slit_trajectories(
            detector_overlap=1.0, phase_shift=math.pi
        ),
    }

    return {
        "englert_sweep": englert_sweep,
        "delayed_choice_eraser": delayed_choice_eraser,
        "grw_eraser_sweep": grw_sweep,
        "copenhagen_cuts": copenhagen_cuts,
        "bohm_trajectories": bohm_modes,
    }


def run_phase4_custom(
    detector_overlap: float = 1.0,
    grw_scale_N: int = 1,
    eraser_mode: str = "off",
) -> dict[str, Any]:
    """Run custom Phase 4 configuration for interactive lab UI / API."""
    c = max(0.0, min(1.0, float(detector_overlap)))
    n_val = int(grw_scale_N)
    mode = str(eraser_mode)

    rho_sd = build_interferometer_density(c)
    englert = englert_metrics_from_density(rho_sd)

    grw = GRWBackend(collapse_rate_lambda=0.05, lab_scale_N=n_val, interaction_time=1.0)
    p_surv = grw.survival_probability(n_val)

    ket_plus = (basis_state((0,)) + basis_state((1,))) / math.sqrt(2.0)
    ket_minus = (basis_state((0,)) - basis_state((1,))) / math.sqrt(2.0)

    if mode == "no_detector":
        eff_c, phi = 1.0, 0.0
    elif mode == "which_way":
        eff_c, phi = 0.0, 0.0
    elif mode == "eraser_plus":
        rho_ww = build_interferometer_density(0.0)
        rho_grw = grw.apply_grw_dephasing_channel(
            rho_ww, pointer_qubits=[1], n_qubits=2, lab_scale_N=n_val
        )
        _, _, v_erased = _condition_on_detector_ket(rho_grw, ket_plus)
        eff_c, phi = v_erased, 0.0
    elif mode == "eraser_minus":
        rho_ww = build_interferometer_density(0.0)
        rho_grw = grw.apply_grw_dephasing_channel(
            rho_ww, pointer_qubits=[1], n_qubits=2, lab_scale_N=n_val
        )
        _, _, v_erased = _condition_on_detector_ket(rho_grw, ket_minus)
        eff_c, phi = v_erased, math.pi
    else:
        # 'off' or default: use provided detector_overlap modulated by GRW survival
        eff_c, phi = c * p_surv, 0.0

    bohm = BohmBackend(equilibrium=True)
    traj = bohm.simulate_double_slit_trajectories(
        detector_overlap=eff_c, phase_shift=phi
    )

    return {
        "detector_overlap": c,
        "grw_scale_N": n_val,
        "grw_p_surv": p_surv,
        "eraser_mode": mode,
        "effective_visibility": eff_c,
        "phase_shift": phi,
        "englert": englert,
        "bohm": traj,
    }
