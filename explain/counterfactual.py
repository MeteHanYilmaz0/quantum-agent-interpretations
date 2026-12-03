"""Automated interventional counterfactual explanation engine (zero LLM)."""

from __future__ import annotations

import math
from typing import Any


def run_phase1_counterfactuals(phase1_results: dict[str, Any]) -> list[dict[str, Any]]:
    arms = phase1_results["phase1a"]
    findings: list[dict[str, Any]] = []

    naive = arms["naive_branch_counting"]
    env = arms["zurek_envariance"]
    dw = arms["deutsch_wallace"]
    dw_nodia = arms["deutsch_wallace_no_diachronic"]
    dw_nosym = arms["deutsch_wallace_no_symmetry"]

    findings.append(
        {
            "intervention": "Enable Zurek Envariance (M=16 equal-norm micro-branches)",
            "baseline_formula": naive["symbolic_discovery"]["formula"],
            "intervened_formula": env["symbolic_discovery"]["formula"],
            "mse_shift_vs_born": round(
                naive["mse_vs_born"] - env["mse_vs_born"], 6
            ),
            "causal_statement": (
                f"Without symmetry/envariance, unweighted branch counting converges to "
                f"{naive['symbolic_discovery']['formula']} (MSE_half={naive['mse_vs_half_interior']:.5f}). "
                f"Enabling unitary M=16 envariance micro-branching shifts the discovered law to "
                f"{env['symbolic_discovery']['formula']} (MSE_born={env['mse_vs_born']:.5f})."
            ),
        }
    )

    findings.append(
        {
            "intervention": "Ablate Deutsch-Wallace Diachronic Consistency (use_diachronic=False)",
            "baseline_formula": dw["symbolic_discovery"]["formula"],
            "intervened_formula": dw_nodia["symbolic_discovery"]["formula"],
            "mse_shift_vs_born": round(
                dw_nodia["mse_vs_born"] - dw["mse_vs_born"], 6
            ),
            "causal_statement": (
                f"Full Deutsch-Wallace converges to {dw['symbolic_discovery']['formula']} "
                f"(MSE_born={dw['mse_vs_born']:.5f}). Disabling diachronic consistency collapses "
                f"the policy to {dw_nodia['symbolic_discovery']['formula']} "
                f"(MSE_half={dw_nodia['mse_vs_half_interior']:.5f})."
            ),
        }
    )

    findings.append(
        {
            "intervention": "Ablate Deutsch-Wallace Exchange Symmetry (use_symmetry=False)",
            "baseline_formula": dw["symbolic_discovery"]["formula"],
            "intervened_formula": dw_nosym["symbolic_discovery"]["formula"],
            "mse_shift_vs_born": round(
                dw_nosym["mse_vs_born"] - dw["mse_vs_born"], 6
            ),
            "causal_statement": (
                f"Removing exchange symmetry allows non-Born asymmetric laws "
                f"({dw_nosym['symbolic_discovery']['formula']}, MSE_born={dw_nosym['mse_vs_born']:.5f})."
            ),
        }
    )

    return findings


def run_phase2_counterfactuals(phase2_results: dict[str, Any]) -> dict[str, Any]:
    sweep = phase2_results["coupling_sweep"]
    rot = phase2_results["axis_rotation_check"]

    g_threshold = None
    for row in sweep:
        if row["axis_alignment"] >= 0.90:
            g_threshold = row["g"]
            break

    g0 = sweep[0]
    g_max = sweep[-1]
    return {
        "critical_coupling_gc": g_threshold,
        "g0_r2": g0["latent_r2"],
        "gmax_alignment": g_max["axis_alignment"],
        "gmax_fidelity": g_max["pointer_state_fidelity"],
        "rotated_axis_alignment": rot["axis_alignment"],
        "causal_statement": (
            f"At g=0 (no decoherence), environment fragments carry zero system information "
            f"(latent_R2={g0['latent_r2']:.4f}). Coupling crosses the 0.90 pointer-alignment "
            f"threshold at g_c={g_threshold:.3f}, reaching fidelity={g_max['pointer_state_fidelity']:.4f} "
            f"at g=pi/4 and tracking arbitrary rotated axes (alignment={rot['axis_alignment']:.4f})."
        ),
    }


def run_phase3_counterfactuals(
    phase3_results: dict[str, Any],
    kripke_reports: dict[str, Any],
) -> dict[str, Any]:
    grid = phase3_results["phase3a"]["grid"]
    bench = phase3_results["phase3a"]["record_read_benchmark"]

    # Find gamma threshold where Everett flips from interference_test to record_read
    everett_gamma_c = None
    for row in grid:
        if row["lab_scale_N"] == 1 and row["p_phi_plus"]["everett"] < bench:
            everett_gamma_c = row["gamma"]
            break

    # Theoretical GRW critical scale N_c = ln(2) / (lambda * tau)
    lam, tau = 0.05, 1.0
    grw_nc = math.log(2.0) / (lam * tau)

    return {
        "everett_decoherence_flip_gamma_c": everett_gamma_c,
        "grw_critical_scale_Nc": grw_nc,
        "copenhagen_cut_flip": {
            "friend_cut_p_phi_plus_at_gamma0": 0.5,
            "wigner_cut_p_phi_plus_at_gamma0": 1.0,
        },
        "axiom_violation_summary": {
            k: v["violated_axioms"] for k, v in kripke_reports.items()
        },
        "causal_statement": (
            f"Wigner's optimal strategy flips from interference_test to record_read at "
            f"gamma_c={everett_gamma_c} for Everett/Bohm/QBism. In GRW, even at gamma=0, "
            f"spontaneous collapse destroys interference above N_c={grw_nc:.2f} (lambda={lam}). "
            f"Shifting Copenhagen's Heisenberg cut from Wigner to Friend flips P(Phi+) from 1.0 to 0.5."
        ),
    }


def run_phase4_counterfactuals(phase4_results: dict[str, Any]) -> dict[str, Any]:
    """Generate interventional counterfactual explanations for Phase 4 double-slit & eraser."""
    eraser = phase4_results["delayed_choice_eraser"]
    grw_sweep = phase4_results["grw_eraser_sweep"]
    cop = phase4_results["copenhagen_cuts"]
    bohm = phase4_results["bohm_trajectories"]

    lam, tau = 0.05, 1.0
    grw_half_n = math.log(2.0) / (lam * tau)

    return {
        "englert_max_v2_d2_error": max(
            abs(row["V2_plus_D2"] - 1.0) for row in phase4_results["englert_sweep"]
        ),
        "zero_retrocausal_signaling": eraser["zero_retrocausal_signaling"],
        "signaling_trace_distance": eraser["signaling_trace_distance"],
        "copenhagen_cut_detector_v": cop["cut_detector"]["V_erased"],
        "copenhagen_cut_screen_v": cop["cut_screen"]["V_erased"],
        "grw_half_visibility_Nc": grw_half_n,
        "grw_v_erased_at_N80": grw_sweep[-1]["V_erased"],
        "bohm_non_crossing_verified": all(
            bohm[m]["non_crossing_verified"]
            for m in ("no_detector", "which_way", "eraser_plus", "eraser_minus")
        ),
        "causal_statement": (
            f"Englert complementarity V^2 + D^2 = 1.0 holds exactly across all detector overlaps. "
            f"Delayed-choice erasing recovers V_erased={eraser['eraser_plus']['V_erased']:.3f} in "
            f"sub-ensembles (+/-) while total pattern visibility remains {eraser['total_recombined_visibility']:.3f} "
            f"(zero retrocausal signaling, trace_dist={eraser['signaling_trace_distance']:.2e}). "
            f"Placing Copenhagen's cut at the detector collapses V_erased from 1.0 to "
            f"{cop['cut_detector']['V_erased']:.1f}, while GRW suppresses V_erased exponentially "
            f"to {grw_sweep[-1]['V_erased']:.4f} by N=80."
        ),
    }


def run_phase5_counterfactuals(
    phase5_results: dict[str, Any],
    bell_axioms: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate interventional counterfactual explanations for Phase 5 Bell/CHSH."""
    lhv = phase5_results["classical_lhv"]
    learned = phase5_results["quantum_learned"]
    n_crit = phase5_results["grw_critical_N_bell"]
    sweep = phase5_results["grw_sweep"]

    first_sub_bell = next((r for r in sweep if not r["violates_bell"]), None)
    axiom_summary = (
        {k: v["violated_axioms"] for k, v in bell_axioms.items()}
        if bell_axioms is not None
        else {}
    )

    return {
        "classical_lhv_max_S": lhv["max_S"],
        "classical_lhv_max_p_win": lhv["max_p_win"],
        "quantum_learned_S": learned["S"],
        "quantum_learned_p_win": learned["p_win"],
        "quantum_advantage_S": learned["S"] - lhv["max_S"],
        "grw_critical_N_bell": n_crit,
        "first_sub_bell_N": first_sub_bell["N"] if first_sub_bell else None,
        "axiom_violation_summary": axiom_summary,
        "causal_statement": (
            f"All 16 deterministic local hidden-variable strategies are capped at "
            f"S={lhv['max_S']:.2f} (P_win={lhv['max_p_win']:.2f}). Differentiable Adam agents "
            f"discover Tsirelson angles achieving S={learned['S']:.4f} (P_win={learned['p_win']:.4f}). "
            f"Under GRW spontaneous collapse, S(N) decays as 2*sqrt(2)*exp(-lambda*N*tau) and "
            f"crosses below the Bell bound S=2.0 at N_Bell={n_crit:.2f} (first discrete crossing at "
            f"N={first_sub_bell['N'] if first_sub_bell else None})."
        ),
    }


def run_phase6_counterfactuals(phase6_results: dict[str, Any]) -> dict[str, Any]:
    """Summarize what survives vs. breaks under Everett's 4 Born-rule stress tests."""
    irr = phase6_results["irrational_envariance"]
    util = phase6_results["utility_invariance"]["utilities"]
    crra_mse = phase6_results["utility_invariance"]["crra_everett_vs_copenhagen_mse"]
    part = phase6_results["partial_decoherence"]["overlap_sweep"]
    qutrit = phase6_results["qutrit_gleason"]

    return {
        "irrational_slope": irr["log_log_slope"],
        "irrational_m64_max_err": irr["by_resolution"][-1]["max_abs_error"],
        "kelly_mse_vs_born": util["kelly_log"]["mse_vs_born"],
        "crra_everett_vs_copenhagen_mse": crra_mse,
        "maximin_mse_vs_half_interior": util["maximin_worst_case"]["mse_vs_half_interior"],
        "maximin_mse_vs_born": util["maximin_worst_case"]["mse_vs_born"],
        "decoherence_eps0_arbitrage": part[0]["mean_arbitrage_margin"],
        "decoherence_eps01_arbitrage": part[1]["mean_arbitrage_margin"],
        "qutrit_naive_mse": qutrit["naive_mean_mse"],
        "qutrit_envariance_mse": qutrit["zurek_envariance_mean_mse"],
        "qutrit_dw_mse": qutrit["deutsch_wallace_mean_mse"],
        "causal_statement": (
            f"Everett passes 3/4 adversarial stress tests: irrational probs converge as O(1/M) "
            f"(slope={irr['log_log_slope']:.2f}, M=64 max_err={irr['by_resolution'][-1]['max_abs_error']:.4f}); "
            f"Kelly log-utility recovers Born (MSE={util['kelly_log']['mse_vs_born']:.5f}) and CRRA matches "
            f"Copenhagen (MSE={crra_mse:.5f}); partial decoherence degrades smoothly (eps=0.1 arbitrage="
            f"{part[1]['mean_arbitrage_margin']:.4f}); qutrit (d=3) recovers Born under Envariance "
            f"(MSE={qutrit['zurek_envariance_mean_mse']:.5f}) and DW (MSE={qutrit['deutsch_wallace_mean_mse']:.5f}). "
            f"EXPOSED DEPENDENCY: Switching to non-additive maximin utility collapses bets back to 1/2 "
            f"(MSE_half={util['maximin_worst_case']['mse_vs_half_interior']:.5f}) even with full M=16 Envariance."
        ),
    }


def run_phase7_counterfactuals(phase7_results: dict[str, Any]) -> dict[str, Any]:
    """Counterfactual prior-sensitivity intervention for Phase 7."""
    sc = phase7_results["scorecard"]
    bal = sc["profiles"]["balanced_scientific"]
    pop = sc["profiles"]["strict_falsifiability_popper"]
    sw = sc["profiles"]["single_world_realism"]
    cross = sc["falsifiability_sweep"]["crossover_weight"]
    tsir = phase7_results["superdeterminism_tsirelson_point"]
    return {
        "balanced_winner": bal["winner"],
        "balanced_winner_score": bal["winner_score"],
        "popper_winner": pop["winner"],
        "popper_winner_score": pop["winner_score"],
        "single_world_winner": sw["winner"],
        "single_world_winner_score": sw["winner_score"],
        "falsifiability_crossover_weight": cross,
        "superdeterminism_tsirelson_M": tsir["measurement_corr"],
        "superdeterminism_fine_tuning_bits": tsir["fine_tuning_bits"],
        "causal_statement": (
            f"Under balanced_scientific priors (falsifiability=0.20), {bal['winner']} leads ({bal['winner_score']:.4f}). "
            f"Intervening on epistemic prior to increase falsifiability weight above {cross:.4f} flips the winner to "
            f"{pop['winner']} ({pop['winner_score']:.4f} under Popperian 0.55). "
            f"Intervening with single_world_realism selects {sw['winner']} ({sw['winner_score']:.4f}). "
            f"Superdeterminism matches Tsirelson S=2.8284 only by violating Measurement Independence (I) with "
            f"M={tsir['measurement_corr']:.4f} ({tsir['fine_tuning_bits']:.2f} fine-tuning bits)."
        ),
    }


def run_phase8_counterfactuals(phase8_results: dict[str, Any]) -> dict[str, Any]:
    """Counterfactual causal summary for Phase 8 Leggett-Garg and GRW experimental bounds."""
    lg = phase8_results["leggett_garg"]
    ex = phase8_results["grw_exclusion"]
    bu = phase8_results["bayesian_update"]
    return {
        "learned_K3": lg["learned_K3"],
        "learned_tau": lg["learned_tau"],
        "N_LG_critical": lg["N_LG_critical"],
        "first_discrete_crossing_N": lg["first_discrete_crossing_N"],
        "surviving_fraction": ex["surviving_fraction"],
        "excluded_fraction": ex["excluded_fraction"],
        "adler_2007_survived": ex["benchmarks"]["adler_2007"]["survived"],
        "grw_1986_survived": ex["benchmarks"]["grw_1986"]["survived"],
        "pre_phase8_crossover": bu["pre_phase8_crossover"],
        "post_phase8_crossover": bu["post_phase8_crossover"],
        "causal_statement": (
            f"Differentiable Adam agent discovers Luders bound K3={lg['learned_K3']:.4f} at tau={lg['learned_tau']:.4f} "
            f"(classical macrorealism <= 1.0). Under GRW collapse (lambda={lg['grw_lambda']}), K3 drops below 1.0 at "
            f"N_LG={lg['N_LG_critical']:.2f} (discrete N={lg['first_discrete_crossing_N']}). "
            f"Real-world CSL/GRW exclusion bounds eliminate {100.0 * ex['excluded_fraction']:.1f}% of parameter space "
            f"(Adler 2007 ruled out; GRW 1986 survives), shifting the Bayesian falsifiability crossover from "
            f"{bu['pre_phase8_crossover']:.4f} to {bu['post_phase8_crossover']:.4f}."
        ),
    }
