"""Phase 3 tests: Wigner's Friend, Frauchiger-Renner, Bohmian rewrite, and Kripke verifier."""

import math

from experiments.phase3_wigners_friend import (
    run_phase3a_single_lab,
    run_phase3b_frauchiger_renner,
)
from explain.epistemic_logic import verify_frauchiger_renner_kripke


def test_phase3a_interpretations_diverge_over_gamma_and_n():
    res = run_phase3a_single_lab()
    grid = res["grid"]

    # gamma=0, N=1: Everett/Bohm/QBism/Wigner-cut = 1.0, Friend-cut = 0.5
    row_0_1 = next(r for r in grid if r["gamma"] == 0.0 and r["lab_scale_N"] == 1)
    assert abs(row_0_1["p_phi_plus"]["everett"] - 1.0) < 1e-9
    assert abs(row_0_1["p_phi_plus"]["copenhagen_friend_cut"] - 0.5) < 1e-9
    assert abs(row_0_1["p_phi_plus"]["copenhagen_wigner_cut"] - 1.0) < 1e-9
    assert row_0_1["bohm_memory_rewrite_rate"] > 0.45

    # gamma=0, N=50: GRW loses interference due to macroscopic scale!
    row_0_50 = next(r for r in grid if r["gamma"] == 0.0 and r["lab_scale_N"] == 50)
    assert row_0_50["p_phi_plus"]["grw"] < 0.60
    assert row_0_50["optimal_wigner_action"]["grw"] == "record_read"
    assert row_0_50["optimal_wigner_action"]["everett"] == "interference_test"


def test_phase3b_frauchiger_renner_exact_amplitudes_and_kripke():
    p3b = run_phase3b_frauchiger_renner(grw_scale_N=50)
    ev = p3b["interpretations"]["everett"]
    assert abs(ev["p_w1_ok_w2_ok"] - 1.0 / 12.0) < 1e-6
    assert ev["p_w1_ok_f2_0"] < 1e-6
    assert ev["p_f1_1_w2_ok"] < 1e-6
    assert ev["p_f2_1_r_0"] < 1e-6

    kripke = verify_frauchiger_renner_kripke(p3b)
    assert kripke["everett"]["violated_axioms"] == ["S"]
    assert kripke["grw"]["violated_axioms"] == ["Q"]
    assert kripke["copenhagen_friend_cut"]["violated_axioms"] == ["Q"]
    assert kripke["qbism"]["violated_axioms"] == ["C"]
    assert kripke["bohm_equilibrium"]["violated_axioms"] == ["M"]
