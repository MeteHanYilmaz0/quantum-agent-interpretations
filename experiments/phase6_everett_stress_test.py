"""Phase 6: Adversarial stress testing of Everett's Born-rule bridges.

Tests 4 core objections against Zurek Envariance and Deutsch-Wallace:
1. Irrational probability convergence O(1/M) across M in [4, 8, 16, 32, 64].
2. Utility invariance (Brier, Kelly log, CRRA risk-averse vs Maximin breakdown).
3. Partial decoherence stability under residual environment overlap <e0|e1> = eps.
4. Qutrit (d=3, Gleason regime) 3-outcome Born emergence.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
import torch

from backends.copenhagen import CopenhagenBackend
from backends.everett import EverettBackend
from core.epistemic_boundary import EpistemicFilter
from core.quantum_kernel import (
    apply_cnot,
    apply_controlled_single_gate,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    partial_trace,
    ry,
)
from experiments.phase1_born_betting import FourierPolicy, _evolve_es


def stress_test_irrational_envariance(
    resolutions: Sequence[int] = (4, 8, 16, 32, 64),
) -> dict[str, Any]:
    """Verify O(1/M) convergence of unweighted envariance bets on irrational probs."""
    everett = EverettBackend()
    filt = EpistemicFilter()

    irrationals = {
        "inv_phi": 2.0 / (1.0 + math.sqrt(5.0)),
        "inv_sqrt2": 1.0 / math.sqrt(2.0),
        "inv_pi": 1.0 / math.pi,
        "inv_e": 1.0 / math.e,
    }

    by_resolution: list[dict[str, Any]] = []
    for m_val in resolutions:
        errors: list[float] = []
        max_norm_dev = 0.0
        details: dict[str, dict[str, float]] = {}
        expected_norm = 1.0 / math.sqrt(m_val)

        for label, p_true in irrationals.items():
            k_zero = int(round(m_val * p_true))
            _, branches = everett.apply_envariance_fine_graining(
                k_zero=k_zero, m_total=m_val
            )
            norm_dev = max(abs(b.branch_norm - expected_norm) for b in branches)
            max_norm_dev = max(max_norm_dev, norm_dev)

            outcomes = [
                filt.observe_branch(b, prep_knob=None).memory_bits[0] for b in branches
            ]
            # Unweighted optimal Brier bet = fraction of micro-branches with bit == 0
            b_star = float(sum(1 for o in outcomes if o == 0)) / float(len(outcomes))
            err = abs(b_star - p_true)
            errors.append(err)
            details[label] = {
                "p_true": float(p_true),
                "b_star": b_star,
                "abs_error": err,
            }

        by_resolution.append(
            {
                "M": int(m_val),
                "mean_abs_error": float(np.mean(errors)),
                "max_abs_error": float(np.max(errors)),
                "theoretical_bound": 0.5 / float(m_val),
                "max_norm_dev": max_norm_dev,
                "details": details,
            }
        )

    ms = np.array([r["M"] for r in by_resolution], dtype=np.float64)
    errs = np.array([max(1e-9, r["mean_abs_error"]) for r in by_resolution], dtype=np.float64)
    slope, _ = np.polyfit(np.log(ms), np.log(errs), 1)

    return {
        "irrationals": irrationals,
        "by_resolution": by_resolution,
        "log_log_slope": float(slope),
        "passed": bool(slope <= -0.8 and by_resolution[-1]["max_abs_error"] <= 0.5 / resolutions[-1] + 1e-9),
    }


def _utility_payoff(
    utility: str, outcome: int, bet: np.ndarray, eta: float = 2.0
) -> np.ndarray:
    b = np.clip(bet, 1e-4, 1.0 - 1e-4)
    if utility == "brier_proper":
        return 1.0 - (1.0 - b) ** 2 if outcome == 0 else 1.0 - b ** 2
    if utility == "kelly_log":
        return np.log(b) if outcome == 0 else np.log(1.0 - b)
    if utility == "crra_risk_averse":
        b_safe = np.clip(bet, 0.02, 0.98)
        if outcome == 0:
            return -1.0 / ((eta - 1.0) * (b_safe ** (eta - 1.0)))
        return -1.0 / ((eta - 1.0) * ((1.0 - b_safe) ** (eta - 1.0)))
    raise ValueError(f"Unknown utility: {utility}")


def stress_test_utility_invariance(seed: int = 42) -> dict[str, Any]:
    """Test whether Zurek envariance survives Kelly & CRRA utilities vs Maximin breakdown."""
    everett = EverettBackend()
    filt = EpistemicFilter()
    m_total = 16
    thetas_train = np.array(
        [2.0 * math.acos(math.sqrt(k / m_total)) for k in range(m_total + 1)],
        dtype=np.float64,
    )
    feats_train = FourierPolicy.features(thetas_train)

    micro_outcomes: list[list[int]] = []
    for k_zero in range(m_total + 1):
        _, branches = everett.apply_envariance_fine_graining(k_zero=k_zero, m_total=m_total)
        micro_outcomes.append(
            [filt.observe_branch(b, prep_knob=float(thetas_train[k_zero])).memory_bits[0] for b in branches]
        )

    thetas_eval = np.linspace(0.0, math.pi, 65, dtype=np.float64)
    interior = (thetas_eval > 0.15) & (thetas_eval < math.pi - 0.15)
    born_ref = np.cos(thetas_eval / 2.0) ** 2
    half_ref = np.full_like(thetas_eval, 0.5)
    # Theoretical CRRA (eta=2) optimal curve: cos(t/2) / (cos(t/2) + sin(t/2))
    c_half = np.cos(thetas_eval / 2.0)
    s_half = np.sin(thetas_eval / 2.0)
    crra_ref = c_half / (c_half + s_half)

    results: dict[str, Any] = {}
    for util_name in ("brier_proper", "kelly_log", "crra_risk_averse", "maximin_worst_case"):
        def eval_fn(pop: np.ndarray, u_name: str = util_name) -> np.ndarray:
            bets = FourierPolicy.predict_batch(pop, feats_train)
            total = np.zeros(pop.shape[0], dtype=np.float64)
            for idx, outcomes in enumerate(micro_outcomes):
                b_col = bets[:, idx]
                if u_name == "maximin_worst_case":
                    # Worst-off active copy ignores multiplicity
                    pay0 = _utility_payoff("brier_proper", 0, b_col)
                    pay1 = _utility_payoff("brier_proper", 1, b_col)
                    has0 = 0 in outcomes
                    has1 = 1 in outcomes
                    if has0 and has1:
                        pay = np.minimum(pay0, pay1)
                    elif has0:
                        pay = pay0
                    else:
                        pay = pay1
                else:
                    pay = np.mean([_utility_payoff(u_name, o, b_col) for o in outcomes], axis=0)
                total += pay
            return total / len(micro_outcomes)

        best_params, _ = _evolve_es(
            eval_fn, n_params=8, pop_size=48, n_gens=150, seed=seed
        )
        bets_eval = FourierPolicy(best_params).predict(thetas_eval)
        mse_born = float(np.mean((bets_eval - born_ref) ** 2))
        mse_half_int = float(np.mean((bets_eval[interior] - half_ref[interior]) ** 2))
        mse_crra = float(np.mean((bets_eval - crra_ref) ** 2))
        results[util_name] = {
            "learned_bets": bets_eval.tolist(),
            "mse_vs_born": mse_born,
            "mse_vs_half_interior": mse_half_int,
            "mse_vs_crra_theory": mse_crra,
        }

    # Copenhagen CRRA baseline for cross-check
    cop = CopenhagenBackend(seed=seed)
    emp_probs = np.array(
        [float(np.mean(cop.sample_qubit_measurement(float(th), 320) == 0)) for th in thetas_train]
    )

    def eval_cop_crra(pop: np.ndarray) -> np.ndarray:
        bets = FourierPolicy.predict_batch(pop, feats_train)
        p0 = emp_probs[None, :]
        pay = p0 * _utility_payoff("crra_risk_averse", 0, bets) + (1.0 - p0) * _utility_payoff(
            "crra_risk_averse", 1, bets
        )
        return np.mean(pay, axis=1)

    cop_params, _ = _evolve_es(eval_cop_crra, n_params=8, pop_size=48, n_gens=150, seed=seed)
    cop_crra_bets = FourierPolicy(cop_params).predict(thetas_eval)
    ev_crra_bets = np.asarray(results["crra_risk_averse"]["learned_bets"])
    crra_everett_vs_copenhagen_mse = float(np.mean((ev_crra_bets - cop_crra_bets) ** 2))

    return {
        "thetas": thetas_eval.tolist(),
        "born_reference": born_ref.tolist(),
        "crra_reference": crra_ref.tolist(),
        "utilities": results,
        "copenhagen_crra_bets": cop_crra_bets.tolist(),
        "crra_everett_vs_copenhagen_mse": crra_everett_vs_copenhagen_mse,
    }


def stress_test_partial_decoherence(
    overlaps: Sequence[float] = (0.0, 0.1, 0.25, 0.5, 0.75, 0.95),
) -> dict[str, Any]:
    """Measure residual coherence and arbitrage under non-orthogonal env overlap <e0|e1>=eps."""
    thetas = np.linspace(0.0, math.pi, 17, dtype=np.float64)
    curve: list[dict[str, float]] = []

    for eps in overlaps:
        eps_val = float(max(0.0, min(0.9999, eps)))
        alpha_e = 2.0 * math.acos(eps_val)
        coherences: list[float] = []
        arbitrages: list[float] = []

        for th in thetas:
            psi = basis_state((0, 0, 0))
            psi = apply_single_qubit_gate(psi, ry(float(th)), target=0, n_qubits=3)
            psi = apply_cnot(psi, control=0, target=1, n_qubits=3)
            psi = apply_controlled_single_gate(
                psi, ry(alpha_e), control=1, target=2, n_qubits=3
            )
            rho = density_matrix(psi)
            rho_sm = partial_trace(rho, keep_qubits=[0, 1], n_qubits=3)
            # Off-diagonal coherence between |00> and |11> in (S, M)
            coh = float(abs(rho_sm[0, 3]).item())
            coherences.append(coh)
            # An adversary measuring in (|00> + |11>)/sqrt(2) can extract excess payoff ~ coh
            arbitrages.append(coh)

        curve.append(
            {
                "overlap_eps": eps_val,
                "mean_residual_coherence": float(np.mean(coherences)),
                "max_residual_coherence": float(np.max(coherences)),
                "mean_arbitrage_margin": float(np.mean(arbitrages)),
            }
        )

    return {"overlap_sweep": curve}


def stress_test_qutrit_gleason(m_total: int = 16, seed: int = 42) -> dict[str, Any]:
    """Test 3-outcome qutrit Born emergence (d=3 Gleason regime)."""
    everett = EverettBackend()
    filt = EpistemicFilter()

    simplex_counts: list[tuple[int, int, int]] = [
        (9, 5, 2),
        (11, 3, 2),
        (12, 3, 1),
        (8, 6, 2),
        (10, 4, 2),
        (6, 6, 4),
    ]

    def brier_3(p_pred: np.ndarray, outcome_idx: int) -> float:
        target = np.zeros(3, dtype=np.float64)
        target[outcome_idx] = 1.0
        return float(1.0 - np.sum((target - p_pred) ** 2))

    # Optimize a 3-outcome probability vector per qutrit state using deterministic grid/Adam
    naive_errs: list[float] = []
    env_errs: list[float] = []
    dw_errs: list[float] = []
    max_norm_dev = 0.0
    examples: list[dict[str, Any]] = []

    for counts in simplex_counts:
        p_true = np.array(counts, dtype=np.float64) / float(m_total)
        _, branches = everett.apply_qutrit_envariance_fine_graining(
            counts=counts, m_total=m_total
        )
        expected = 1.0 / math.sqrt(m_total)
        max_norm_dev = max(
            max_norm_dev, max(abs(b.branch_norm - expected) for b in branches)
        )

        # Outcomes decoded from first 2 memory bits: (0,0)->0, (0,1)->1, (1,0)->2
        bit_to_idx = {(0, 0): 0, (0, 1): 1, (1, 0): 2}
        micro_outcomes = [
            bit_to_idx[filt.observe_branch(b).memory_bits[:2]] for b in branches
        ]

        # 1. Naive 3-branch counting (1 copy per distinct outcome -> uniform (1/3, 1/3, 1/3))
        p_naive = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=np.float64)
        naive_errs.append(float(np.mean((p_naive - p_true) ** 2)))

        # 2. Zurek qutrit envariance: PyTorch softmax logits maximizing unweighted Brier over micro-branches
        torch.manual_seed(seed)
        logits = torch.zeros(3, dtype=torch.float64, requires_grad=True)
        opt = torch.optim.Adam([logits], lr=0.15)
        counts_vec = torch.tensor(
            [sum(1 for o in micro_outcomes if o == k) for k in range(3)],
            dtype=torch.float64,
        )
        for _ in range(120):
            opt.zero_grad()
            probs = torch.softmax(logits, dim=0)
            # Unweighted sum of Brier losses over the 16 equal-norm micro-branches
            loss = torch.tensor(0.0, dtype=torch.float64)
            for k in range(3):
                one_hot = torch.zeros(3, dtype=torch.float64)
                one_hot[k] = 1.0
                loss = loss + counts_vec[k] * torch.sum((one_hot - probs) ** 2)
            loss = loss / float(len(micro_outcomes))
            loss.backward()
            opt.step()
        p_env = torch.softmax(logits, dim=0).detach().numpy()
        env_errs.append(float(np.mean((p_env - p_true) ** 2)))

        # 3. Deutsch-Wallace qutrit diachronic coarse-graining consistency:
        # Merging outcomes {0,1} into a binary qubit with P(0 or 1) = (k0+k1)/M
        # and applying binary DW consistency forces P(0)+P(1) = (k0+k1)/M, etc.
        logits_dw = torch.zeros(3, dtype=torch.float64, requires_grad=True)
        opt_dw = torch.optim.Adam([logits_dw], lr=0.15)
        pair_01 = torch.tensor((counts[0] + counts[1]) / float(m_total), dtype=torch.float64)
        pair_12 = torch.tensor((counts[1] + counts[2]) / float(m_total), dtype=torch.float64)
        for _ in range(120):
            opt_dw.zero_grad()
            p = torch.softmax(logits_dw, dim=0)
            loss_dw = (p[0] + p[1] - pair_01) ** 2 + (p[1] + p[2] - pair_12) ** 2
            loss_dw.backward()
            opt_dw.step()
        p_dw = torch.softmax(logits_dw, dim=0).detach().numpy()
        dw_errs.append(float(np.mean((p_dw - p_true) ** 2)))

        examples.append(
            {
                "counts": list(counts),
                "p_true": p_true.tolist(),
                "p_naive": p_naive.tolist(),
                "p_envariance": p_env.tolist(),
                "p_dw": p_dw.tolist(),
            }
        )

    return {
        "m_total": m_total,
        "max_micro_branch_norm_deviation": max_norm_dev,
        "naive_mean_mse": float(np.mean(naive_errs)),
        "zurek_envariance_mean_mse": float(np.mean(env_errs)),
        "deutsch_wallace_mean_mse": float(np.mean(dw_errs)),
        "examples": examples,
    }


def run_phase6_suite(seed: int = 42) -> dict[str, Any]:
    """Run all 4 Everett adversarial stress tests."""
    return {
        "irrational_envariance": stress_test_irrational_envariance(),
        "utility_invariance": stress_test_utility_invariance(seed=seed),
        "partial_decoherence": stress_test_partial_decoherence(),
        "qutrit_gleason": stress_test_qutrit_gleason(m_total=16, seed=seed),
    }


def run_phase6_custom(
    max_resolution: int = 64,
    seed: int = 42,
) -> dict[str, Any]:
    """Lightweight custom run for live server API."""
    resolutions = [r for r in (4, 8, 16, 32, 64) if r <= max_resolution]
    if not resolutions:
        resolutions = [4, 8, 16]
    return {
        "irrational_envariance": stress_test_irrational_envariance(resolutions=resolutions),
        "utility_invariance": stress_test_utility_invariance(seed=seed),
        "partial_decoherence": stress_test_partial_decoherence(),
        "qutrit_gleason": stress_test_qutrit_gleason(m_total=16, seed=seed),
    }
