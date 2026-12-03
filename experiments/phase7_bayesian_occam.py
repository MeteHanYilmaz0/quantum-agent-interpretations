"""Phase 7: Superdeterminism (I-violation), RQM, 7-Interpretation Bell Matrix,
and Bayesian / Occam Prior-Sensitivity Comparator.
"""

from __future__ import annotations

import math
from typing import Any

from backends.rqm import RQMBackend
from backends.superdeterminism import SuperdeterminismBackend
from explain.bayesian_occam import compute_bayesian_occam_scorecard
from explain.epistemic_logic import verify_full_bell_matrix


def _default_phase5_stub() -> dict[str, Any]:
    return {
        "interpretations": {
            "classical_lhv": {"S": 2.0},
            "bohm": {"S": 2.0 * math.sqrt(2.0)},
            "everett": {"S": 2.0 * math.sqrt(2.0)},
            "copenhagen": {"S": 2.0 * math.sqrt(2.0)},
            "qbism": {"S": 2.0 * math.sqrt(2.0)},
            "grw": {"S": 1.0005, "S_at_N1": 2.0 * math.sqrt(2.0), "lab_scale_N": 10, "macroscopic_violates_bell": False},
        }
    }


def run_phase7_suite(
    existing_results: dict[str, Any] | None = None,
    custom_weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Run Phase 7 experiments across all 7 quantum interpretations."""
    sd = SuperdeterminismBackend()
    rqm = RQMBackend()

    corr_values = [0.0, 0.1, 0.2, 0.3, round(math.sqrt(2.0) - 1.0, 6), 0.5, 0.7, 0.9, 1.0]
    sd_sweep = [sd.chsh_with_measurement_dependence(m) for m in corr_values]
    tsirelson_point = sd.chsh_with_measurement_dependence(math.sqrt(2.0) - 1.0)

    gamma_values = [0.0, 0.25, 0.5, 0.75, 1.0]
    rqm_sweep = [rqm.relational_wigner_friend(g) for g in gamma_values]

    phase5_data = (existing_results or {}).get("phase5") or _default_phase5_stub()
    bell_matrix_7 = verify_full_bell_matrix(
        phase5_data,
        superdeterminism_s=tsirelson_point["S"],
        rqm_s=rqm_sweep[0]["chsh_relative_s"],
    )

    scorecard = compute_bayesian_occam_scorecard(
        all_results=existing_results,
        custom_weights=custom_weights,
    )

    balanced = scorecard["profiles"]["balanced_scientific"]
    popper = scorecard["profiles"]["strict_falsifiability_popper"]
    single_world = scorecard["profiles"]["single_world_realism"]
    minimalism = scorecard["profiles"]["epistemic_minimalism"]

    return {
        "superdeterminism_sweep": sd_sweep,
        "superdeterminism_tsirelson_point": tsirelson_point,
        "rqm_sweep": rqm_sweep,
        "bell_matrix_7": bell_matrix_7,
        "scorecard": scorecard,
        "summary": {
            "balanced_winner": balanced["winner"],
            "balanced_winner_score": balanced["winner_score"],
            "popper_winner": popper["winner"],
            "popper_winner_score": popper["winner_score"],
            "single_world_winner": single_world["winner"],
            "single_world_winner_score": single_world["winner_score"],
            "minimalism_winner": minimalism["winner"],
            "minimalism_winner_score": minimalism["winner_score"],
            "falsifiability_crossover_weight": scorecard["falsifiability_sweep"]["crossover_weight"],
        },
    }


def run_phase7_custom(
    weights: dict[str, float] | None = None,
    existing_results: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run Phase 7 with optional user-supplied epistemic prior weights."""
    return run_phase7_suite(existing_results=existing_results, custom_weights=weights)
