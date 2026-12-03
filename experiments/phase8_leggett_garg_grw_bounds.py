"""Phase 8: Leggett-Garg Temporal Macrorealism (K3) and Real-World GRW/CSL
Experimental Exclusion Bounds.

8A. Differentiable PyTorch complex128 Leggett-Garg K3 optimization and GRW
    temporal collapse decay across system size N.
8B. Real-world (log10 r_C, log10 lambda) GRW/CSL exclusion map against
    Majorana X-ray, Vinante cantilever, LISA Pathfinder, Fein matter-wave,
    and theoretical macroscopic localization lower bound.
8C. Post-Phase-8 Bayesian/Occam prior-sensitivity update incorporating the
    surviving/excluded parameter-space fraction into GRW's empirical fit.
"""

from __future__ import annotations

import math
from typing import Any

import torch

from explain.bayesian_occam import (
    INTERPRETATION_ORDER,
    PRIOR_PROFILES,
    _score_profile,
    compute_bayesian_occam_scorecard,
)


def _lg_correlator(dt: torch.Tensor, omega: float = 1.0) -> torch.Tensor:
    """Exact two-time correlator C(dt) = 0.5 * Re Tr({Q(dt), Q(0)} rho_0) on complex128."""
    sigma_x = torch.tensor([[0.0, 1.0], [1.0, 0.0]], dtype=torch.complex128)
    sigma_z = torch.tensor([[1.0, 0.0], [0.0, -1.0]], dtype=torch.complex128)
    rho0 = torch.tensor([[1.0, 0.0], [0.0, 0.0]], dtype=torch.complex128)

    h = 0.5 * omega * sigma_x
    phase = (-1j * h * dt.to(torch.complex128))
    u = torch.linalg.matrix_exp(phase)
    q_t = u.conj().transpose(-2, -1) @ sigma_z @ u
    anti_comm = q_t @ sigma_z + sigma_z @ q_t
    val = 0.5 * torch.trace(anti_comm @ rho0).real
    return val


def _run_leggett_garg_section(lam: float = 0.05, seed: int = 42) -> dict[str, Any]:
    torch.manual_seed(seed)
    omega = 1.0

    # Differentiable Adam agent learning optimal measurement interval tau maximizing K3(tau)
    tau = torch.tensor(0.25, dtype=torch.float64, requires_grad=True)
    optimizer = torch.optim.Adam([tau], lr=0.05)

    for _ in range(150):
        optimizer.zero_grad()
        c12 = _lg_correlator(tau, omega=omega)
        c23 = _lg_correlator(tau, omega=omega)
        c13 = _lg_correlator(2.0 * tau, omega=omega)
        k3 = c12 + c23 - c13
        loss = -k3
        loss.backward()
        optimizer.step()

    with torch.no_grad():
        learned_tau = float(tau.item())
        learned_k3 = float((_lg_correlator(tau, omega) + _lg_correlator(tau, omega) - _lg_correlator(2.0 * tau, omega)).item())

    # Sweep tau in [0, pi]
    tau_sweep: list[dict[str, float]] = []
    with torch.no_grad():
        for i in range(65):
            t_val = math.pi * i / 64.0
            t_t = torch.tensor(t_val, dtype=torch.float64)
            k3_val = float((2.0 * _lg_correlator(t_t, omega) - _lg_correlator(2.0 * t_t, omega)).item())
            tau_sweep.append({"tau": round(t_val, 5), "K3": round(k3_val, 6)})

    # GRW temporal collapse decay at optimal tau = pi / 3
    tau_opt = math.pi / 3.0
    grw_n_sweep: list[dict[str, Any]] = []
    first_discrete_crossing_n: int | None = None
    for n in range(1, 21):
        k3_grw = 2.0 * math.exp(-lam * n * tau_opt) * math.cos(tau_opt) - math.exp(-2.0 * lam * n * tau_opt) * math.cos(2.0 * tau_opt)
        violates_mr = k3_grw > 1.0 + 1e-9
        if not violates_mr and first_discrete_crossing_n is None:
            first_discrete_crossing_n = n
        grw_n_sweep.append(
            {
                "N": n,
                "K3_grw": round(float(k3_grw), 6),
                "violates_macrorealism": violates_mr,
            }
        )

    n_lg_critical = -math.log(math.sqrt(3.0) - 1.0) / (lam * tau_opt)

    return {
        "learned_tau": round(learned_tau, 6),
        "learned_K3": round(learned_k3, 6),
        "classical_bound": 1.0,
        "luders_bound": 1.5,
        "optimal_tau": round(tau_opt, 6),
        "grw_lambda": float(lam),
        "N_LG_critical": round(float(n_lg_critical), 4),
        "first_discrete_crossing_N": first_discrete_crossing_n,
        "tau_sweep": tau_sweep,
        "grw_n_sweep": grw_n_sweep,
    }


def _bound_xray_majorana(log_rc: float) -> float:
    return -10.28 + 2.0 * (log_rc + 7.0)


def _bound_cantilever_vinante(log_rc: float) -> float:
    return -10.70 + 1.5 * abs(log_rc + 7.0)


def _bound_lisa_pathfinder(log_rc: float) -> float:
    return -11.00 + 2.0 * abs(log_rc + 5.0)


def _bound_matter_wave_fein(log_rc: float) -> float:
    return -7.00 + 1.0 * abs(log_rc + 7.0)


def _bound_theoretical_macro_lower(log_rc: float) -> float:
    return -17.00 - 2.0 * max(0.0, -7.0 - log_rc) + 0.5 * max(0.0, log_rc + 7.0)


def _evaluate_grw_point(log_rc: float, log_lam: float) -> dict[str, Any]:
    upper_bounds = {
        "xray_majorana": _bound_xray_majorana(log_rc),
        "cantilever_vinante": _bound_cantilever_vinante(log_rc),
        "lisa_pathfinder": _bound_lisa_pathfinder(log_rc),
        "matter_wave_fein": _bound_matter_wave_fein(log_rc),
    }
    lower_bound = _bound_theoretical_macro_lower(log_rc)
    excluded_by = [name for name, u_val in upper_bounds.items() if log_lam > u_val]
    if log_lam < lower_bound:
        excluded_by.append("theoretical_macro_lower")
    return {
        "log_rc": float(log_rc),
        "log_lam": float(log_lam),
        "survived": len(excluded_by) == 0,
        "excluded_by": excluded_by,
    }


def _run_grw_exclusion_section() -> dict[str, Any]:
    log_rc_vals = [round(-8.0 + 0.1 * i, 4) for i in range(41)]
    log_lam_vals = [round(-19.0 + 0.35 * j, 4) for j in range(41)]

    total_points = len(log_rc_vals) * len(log_lam_vals)
    surviving_points = 0
    for lrc in log_rc_vals:
        for llam in log_lam_vals:
            if _evaluate_grw_point(lrc, llam)["survived"]:
                surviving_points += 1

    surviving_fraction = round(surviving_points / total_points, 6)
    excluded_fraction = round(1.0 - surviving_fraction, 6)

    boundary_curves: list[dict[str, float]] = []
    for lrc in log_rc_vals:
        boundary_curves.append(
            {
                "log_rc": lrc,
                "xray_majorana": round(_bound_xray_majorana(lrc), 4),
                "cantilever_vinante": round(_bound_cantilever_vinante(lrc), 4),
                "lisa_pathfinder": round(_bound_lisa_pathfinder(lrc), 4),
                "matter_wave_fein": round(_bound_matter_wave_fein(lrc), 4),
                "theoretical_macro_lower": round(_bound_theoretical_macro_lower(lrc), 4),
            }
        )

    adler_2007 = _evaluate_grw_point(-7.0, -8.0)
    grw_1986 = _evaluate_grw_point(-7.0, -16.0)

    return {
        "grid_shape": [len(log_rc_vals), len(log_lam_vals)],
        "total_points": total_points,
        "surviving_points": surviving_points,
        "surviving_fraction": surviving_fraction,
        "excluded_fraction": excluded_fraction,
        "boundary_curves": boundary_curves,
        "benchmarks": {
            "adler_2007": adler_2007,
            "grw_1986": grw_1986,
        },
    }


def _run_post_phase8_bayesian_update(
    existing_results: dict[str, Any] | None,
    excluded_fraction: float,
) -> dict[str, Any]:
    base_sc = compute_bayesian_occam_scorecard(existing_results)
    pre_crossover = float(base_sc["falsifiability_sweep"]["crossover_weight"])

    # Deep copy criteria and apply parameter-space exclusion penalty to GRW
    updated_criteria = {
        k: dict(v) for k, v in base_sc["criteria"].items()
    }
    grw_fit_pre = float(updated_criteria["grw"]["empirical_fit"])
    grw_fit_post = round(max(0.50, grw_fit_pre - 0.15 * excluded_fraction), 4)
    updated_criteria["grw"]["empirical_fit"] = grw_fit_post

    profiles_out: dict[str, Any] = {}
    for prof_name, prof_cfg in PRIOR_PROFILES.items():
        scored = _score_profile(
            updated_criteria,
            prof_cfg["weights"],
            single_world_multiplier=float(prof_cfg["single_world_multiplier"]),
        )
        scored["label"] = prof_cfg["label"]
        profiles_out[prof_name] = scored

    # Exact updated crossover w_f* between Everett and GRW
    base_non_f = 0.35 + 0.25 + 0.20
    r_emp = 0.35 / base_non_f
    r_occ = 0.25 / base_non_f
    r_ax = 0.20 / base_non_f
    ev = updated_criteria["everett"]
    gr = updated_criteria["grw"]
    ev_non_f = r_emp * ev["empirical_fit"] + r_occ * ev["occam_parsimony"] + r_ax * ev["axiom_preservation"]
    gr_non_f = r_emp * gr["empirical_fit"] + r_occ * gr["occam_parsimony"] + r_ax * gr["axiom_preservation"]
    denom = (ev_non_f - gr_non_f) + (gr["falsifiability"] - ev["falsifiability"])
    post_crossover = round((ev_non_f - gr_non_f) / denom, 4) if abs(denom) > 1e-9 else 0.5

    return {
        "grw_fit_pre": grw_fit_pre,
        "grw_fit_post": grw_fit_post,
        "pre_phase8_crossover": pre_crossover,
        "post_phase8_crossover": post_crossover,
        "profiles": profiles_out,
        "interpretation_order": list(INTERPRETATION_ORDER),
    }


def run_phase8_suite(
    existing_results: dict[str, Any] | None = None,
    lam: float = 0.05,
    seed: int = 42,
) -> dict[str, Any]:
    """Run Phase 8: Leggett-Garg temporal macrorealism + real-world GRW bounds + Bayesian update."""
    lg = _run_leggett_garg_section(lam=lam, seed=seed)
    grw_bounds = _run_grw_exclusion_section()
    bayesian_update = _run_post_phase8_bayesian_update(
        existing_results=existing_results,
        excluded_fraction=grw_bounds["excluded_fraction"],
    )
    return {
        "leggett_garg": lg,
        "grw_exclusion": grw_bounds,
        "bayesian_update": bayesian_update,
    }


def run_phase8_custom(lam: float = 0.05, seed: int = 42) -> dict[str, Any]:
    """Live API endpoint helper for Phase 8."""
    return run_phase8_suite(existing_results=None, lam=lam, seed=seed)
