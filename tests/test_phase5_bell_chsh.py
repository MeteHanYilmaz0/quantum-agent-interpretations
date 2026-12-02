"""Phase 5 tests: Bell/CHSH Classical LHV, Tsirelson Adam learning, GRW N sweep, and Bell axioms."""

import math

import torch

from experiments.phase5_bell_chsh import (
    build_phi_plus_density,
    chsh_expectation_and_win,
    exhaustive_classical_lhv,
    run_phase5_custom,
    run_phase5_suite,
)
from explain.epistemic_logic import verify_bell_chsh_axioms


def test_classical_lhv_exhaustive_bound():
    lhv = exhaustive_classical_lhv()
    assert lhv["n_strategies"] == 16
    assert abs(lhv["max_S"] - 2.0) < 1e-12
    assert abs(lhv["max_p_win"] - 0.75) < 1e-12


def test_chsh_differentiable_and_tsirelson_learning():
    rho = build_phi_plus_density()
    a0 = torch.tensor(0.0, dtype=torch.float64, requires_grad=True)
    a1 = torch.tensor(math.pi / 2.0, dtype=torch.float64, requires_grad=True)
    b0 = torch.tensor(math.pi / 4.0, dtype=torch.float64, requires_grad=True)
    b1 = torch.tensor(-math.pi / 4.0, dtype=torch.float64, requires_grad=True)
    s_val, p_win = chsh_expectation_and_win(a0, a1, b0, b1, rho)
    assert abs(float(s_val.item()) - 2.0 * math.sqrt(2.0)) < 1e-9
    assert abs(float(p_win.item()) - (0.5 + math.sqrt(2.0) / 4.0)) < 1e-9

    res = run_phase5_suite(seed=42)
    learned = res["quantum_learned"]
    assert learned["S"] > 2.825
    assert learned["p_win"] > 0.853


def test_grw_bell_sweep_and_critical_scale():
    res = run_phase5_suite(seed=42)
    assert abs(res["grw_critical_N_bell"] - 6.9314718) < 1e-4
    sweep = {row["N"]: row for row in res["grw_sweep"]}
    assert list(sweep.keys()) == [0, 2, 5, 7, 10, 20, 40]
    assert sweep[0]["S"] > 2.825
    assert sweep[5]["S"] > 2.0
    assert sweep[7]["S"] < 2.0
    assert sweep[40]["S"] < 0.5


def test_bell_chsh_axioms_and_custom():
    res = run_phase5_suite(seed=42)
    axioms = verify_bell_chsh_axioms(res)
    assert set(axioms.keys()) == {
        "classical_lhv",
        "bohm",
        "everett",
        "copenhagen",
        "qbism",
        "grw",
    }
    assert axioms["classical_lhv"]["violated_axioms"] == []
    assert axioms["bohm"]["violated_axioms"] == ["L"]
    assert axioms["everett"]["violated_axioms"] == ["S"]
    assert axioms["copenhagen"]["violated_axioms"] == ["R"]
    assert axioms["qbism"]["violated_axioms"] == ["R"]
    assert axioms["grw"]["violated_axioms"] == ["L"]
    for rep in axioms.values():
        assert rep["contradiction_avoided"] is True

    custom = run_phase5_custom(grw_scale_N=10, seed=42)
    assert custom["grw_scale_N"] == 10
    assert custom["grw_custom"]["S"] < 2.0
    assert custom["grw_custom"]["violates_bell"] is False
