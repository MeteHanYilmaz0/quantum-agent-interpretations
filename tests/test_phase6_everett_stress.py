"""Phase 6 tests: Adversarial stress testing of Everett's Born-rule bridges."""

from pathlib import Path

from core.epistemic_boundary import audit_no_cheating
from experiments.phase6_everett_stress_test import (
    stress_test_irrational_envariance,
    stress_test_partial_decoherence,
    stress_test_qutrit_gleason,
    stress_test_utility_invariance,
)


def test_everett_still_passes_zero_circularity_ast_after_qutrit_upgrade():
    root = Path(__file__).resolve().parent.parent
    res = audit_no_cheating(
        [
            root / "core" / "quantum_kernel.py",
            root / "backends" / "everett.py",
        ]
    )
    assert res["passed"], f"Forbidden random usage found: {res['violations']}"


def test_irrational_envariance_converges_as_o_1_over_m():
    res = stress_test_irrational_envariance(resolutions=(4, 8, 16, 32, 64))
    assert res["passed"]
    assert res["log_log_slope"] <= -0.8
    assert res["by_resolution"][-1]["max_norm_dev"] < 1e-10
    assert res["by_resolution"][-1]["max_abs_error"] <= 0.5 / 64 + 1e-9


def test_utility_invariance_kelly_crra_and_maximin_breakdown():
    res = stress_test_utility_invariance(seed=42)
    u = res["utilities"]
    assert u["brier_proper"]["mse_vs_born"] < 0.005
    assert u["kelly_log"]["mse_vs_born"] < 0.005
    assert res["crra_everett_vs_copenhagen_mse"] < 0.005
    # Maximin ignores copy multiplicity -> collapses back to 0.5!
    assert u["maximin_worst_case"]["mse_vs_half_interior"] < 0.01
    assert u["maximin_worst_case"]["mse_vs_born"] > 0.05


def test_partial_decoherence_smooth_stability():
    res = stress_test_partial_decoherence(overlaps=(0.0, 0.1, 0.25, 0.5, 0.75, 0.95))
    sweep = res["overlap_sweep"]
    assert sweep[0]["mean_arbitrage_margin"] < 1e-12
    assert sweep[1]["mean_arbitrage_margin"] < 0.06
    assert sweep[-1]["mean_arbitrage_margin"] > sweep[1]["mean_arbitrage_margin"]


def test_qutrit_gleason_regime_born_emergence():
    res = stress_test_qutrit_gleason(m_total=16, seed=42)
    assert res["max_micro_branch_norm_deviation"] < 1e-10
    assert res["naive_mean_mse"] > 0.02
    assert res["zurek_envariance_mean_mse"] < 0.002
    assert res["deutsch_wallace_mean_mse"] < 0.002
