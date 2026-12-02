"""Phase 4 tests: Englert complementarity, delayed-choice eraser, GRW, Copenhagen, Bohm trajectories."""

import math

from experiments.phase4_double_slit_eraser import (
    run_phase4_custom,
    run_phase4_suite,
)
from explain.counterfactual import (
    run_phase4_counterfactuals,
    run_phase5_counterfactuals,
)
from experiments.phase5_bell_chsh import run_phase5_suite
from explain.epistemic_logic import verify_bell_chsh_axioms


def test_englert_complementarity_and_delayed_choice_eraser():
    res = run_phase4_suite()
    for row in res["englert_sweep"]:
        assert abs(row["V2_plus_D2"] - 1.0) < 1e-9

    eraser = res["delayed_choice_eraser"]
    assert eraser["bare_visibility"] < 1e-9
    assert abs(eraser["eraser_plus"]["V_erased"] - 1.0) < 1e-9
    assert abs(eraser["eraser_minus"]["V_erased"] - 1.0) < 1e-9
    assert eraser["total_recombined_visibility"] < 1e-9
    assert eraser["zero_retrocausal_signaling"] is True


def test_grw_and_copenhagen_eraser_suppression():
    res = run_phase4_suite()
    for row in res["grw_eraser_sweep"]:
        assert abs(row["V_erased"] - row["V_analytic"]) < 1e-9
        assert abs(row["V_erased"] - math.exp(-0.05 * row["N"])) < 1e-9

    assert res["copenhagen_cuts"]["cut_detector"]["V_erased"] < 1e-9
    assert abs(res["copenhagen_cuts"]["cut_screen"]["V_erased"] - 1.0) < 1e-9


def test_bohm_double_slit_trajectories_and_custom():
    res = run_phase4_suite()
    bohm = res["bohm_trajectories"]
    for mode in ("no_detector", "which_way", "eraser_plus", "eraser_minus"):
        assert mode in bohm
        assert bohm[mode]["non_crossing_verified"] is True
        assert len(bohm[mode]["trajectories"]) == 24

    assert bohm["no_detector"]["visibility"] > 0.7
    assert bohm["which_way"]["visibility"] < 0.25
    assert bohm["eraser_plus"]["visibility"] > 0.7
    assert bohm["eraser_minus"]["visibility"] > 0.7

    custom = run_phase4_custom(detector_overlap=0.5, grw_scale_N=10, eraser_mode="eraser_plus")
    assert abs(custom["grw_p_surv"] - math.exp(-0.5)) < 1e-9
    assert abs(custom["effective_visibility"] - math.exp(-0.5)) < 1e-9
    assert custom["bohm"]["non_crossing_verified"] is True


def test_phase4_and_phase5_counterfactuals():
    p4 = run_phase4_suite()
    cf4 = run_phase4_counterfactuals(p4)
    assert cf4["englert_max_v2_d2_error"] < 1e-9
    assert cf4["zero_retrocausal_signaling"] is True
    assert cf4["bohm_non_crossing_verified"] is True

    p5 = run_phase5_suite(seed=42)
    ax5 = verify_bell_chsh_axioms(p5)
    cf5 = run_phase5_counterfactuals(p5, ax5)
    assert cf5["classical_lhv_max_S"] == 2.0
    assert cf5["quantum_learned_S"] > 2.825
    assert cf5["first_sub_bell_N"] == 7
