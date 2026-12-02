"""Phase 1 tests: 50/50 trap, Zurek envariance, Deutsch-Wallace + ablations, Symbolic Regression."""

import math

from backends.everett import EverettBackend
from experiments.phase1_born_betting import run_phase1a_arm, run_phase1b_blind_memory


def test_envariance_micro_branches_have_equal_norm():
    everett = EverettBackend()
    for k_zero in [0, 3, 8, 13, 16]:
        psi, branches = everett.apply_envariance_fine_graining(k_zero=k_zero, m_total=16)
        assert len(branches) == 16
        expected = 1.0 / math.sqrt(16)
        for b in branches:
            assert abs(b.branch_norm - expected) < 1e-10


def test_naive_branch_counting_falls_into_50_50_trap():
    res = run_phase1a_arm("naive_branch_counting", seed=42)
    assert res["mse_vs_half_interior"] < 0.01
    assert res["symbolic_discovery"]["formula"] == "1/2"


def test_zurek_envariance_discovers_born_rule():
    res = run_phase1a_arm("zurek_envariance", seed=42)
    assert res["max_micro_branch_norm_deviation"] < 1e-10
    assert res["mse_vs_born"] < 0.01
    assert res["symbolic_discovery"]["r2"] > 0.98
    assert "cos(theta/2)**2" in res["symbolic_discovery"]["formula"]


def test_deutsch_wallace_and_ablations():
    full = run_phase1a_arm(
        "deutsch_wallace", use_symmetry=True, use_diachronic=True, seed=42
    )
    assert full["mse_vs_born"] < 0.01
    assert "cos(theta/2)**2" in full["symbolic_discovery"]["formula"]

    no_dia = run_phase1a_arm(
        "deutsch_wallace", use_symmetry=True, use_diachronic=False, seed=42
    )
    assert no_dia["mse_vs_half_interior"] < 0.01
    assert no_dia["symbolic_discovery"]["formula"] == "1/2"


def test_phase1b_blind_memory_diverges():
    res = run_phase1b_blind_memory(n_trials=5, seed=42)
    # Naive ignores experience (all 0.5)
    assert all(abs(v - 0.5) < 1e-9 for v in res["naive_branch_counting"])
    # Envariance updates monotonically with observed k_zeros
    env = res["zurek_envariance"]
    assert env[0] < 0.25 and env[-1] > 0.75
    assert all(env[i] < env[i + 1] for i in range(len(env) - 1))
