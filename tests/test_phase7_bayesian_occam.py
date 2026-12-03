"""Tests for Phase 7: Superdeterminism, RQM, 7-Interpretation Bell Matrix, and Bayesian/Occam Comparator."""

from __future__ import annotations

import math

import pytest

from backends.rqm import RQMBackend
from backends.superdeterminism import SuperdeterminismBackend
from experiments.phase7_bayesian_occam import run_phase7_suite
from explain.bayesian_occam import compute_bayesian_occam_scorecard
from explain.counterfactual import run_phase7_counterfactuals
from explain.epistemic_logic import verify_full_bell_matrix


def test_superdeterminism_violates_I_and_scales_with_M() -> None:
    sd = SuperdeterminismBackend()
    caps = sd.capabilities()
    assert caps.extra["violated_bell_axiom"] == "I"
    assert caps.allows_inter_agent_fact_pasting is True

    r0 = sd.chsh_with_measurement_dependence(0.0)
    r_tsir = sd.chsh_with_measurement_dependence(math.sqrt(2.0) - 1.0)
    r1 = sd.chsh_with_measurement_dependence(1.0)

    assert r0["S"] == pytest.approx(2.0, abs=1e-6)
    assert r0["violates_bell"] is False
    assert r_tsir["S"] == pytest.approx(2.0 * math.sqrt(2.0), abs=1e-5)
    assert r_tsir["violates_bell"] is True
    assert r1["S"] == pytest.approx(4.0, abs=1e-6)
    assert r1["fine_tuning_bits"] > r_tsir["fine_tuning_bits"] > r0["fine_tuning_bits"]


def test_rqm_forbids_fact_pasting_and_relational_wigner() -> None:
    rqm = RQMBackend()
    caps = rqm.capabilities()
    assert caps.allows_inter_agent_fact_pasting is False
    assert caps.extra["violated_bell_axiom"] == "R"

    res_coh = rqm.relational_wigner_friend(0.0)
    res_dec = rqm.relational_wigner_friend(0.75)

    assert res_coh["friend_has_definite_fact"] is True
    assert res_coh["absolute_fact_exists"] is False
    assert res_coh["wigner_sees_coherence"] == pytest.approx(1.0, abs=1e-6)
    assert res_dec["wigner_sees_coherence"] == pytest.approx(0.25, abs=1e-6)


def test_full_bell_matrix_covers_all_four_axioms() -> None:
    p7 = run_phase7_suite()
    mat = p7["bell_matrix_7"]
    expected = {
        "classical_lhv",
        "everett",
        "grw",
        "bohm",
        "qbism",
        "rqm",
        "copenhagen",
        "superdeterminism",
    }
    assert set(mat.keys()) == expected
    assert mat["bohm"]["violated_axioms"] == ["L"]
    assert mat["everett"]["violated_axioms"] == ["S"]
    assert mat["copenhagen"]["violated_axioms"] == ["R"]
    assert mat["qbism"]["violated_axioms"] == ["R"]
    assert mat["rqm"]["violated_axioms"] == ["R"]
    assert mat["superdeterminism"]["violated_axioms"] == ["I"]
    assert all(rep["contradiction_avoided"] for rep in mat.values())


def test_bayesian_occam_prior_profiles_and_crossover() -> None:
    sc = compute_bayesian_occam_scorecard()
    profs = sc["profiles"]

    assert profs["balanced_scientific"]["winner"] == "everett"
    assert profs["strict_falsifiability_popper"]["winner"] == "grw"
    assert profs["single_world_realism"]["winner"] in {"grw", "bohm"}
    assert profs["epistemic_minimalism"]["winner"] == "everett"

    cross = sc["falsifiability_sweep"]["crossover_weight"]
    assert 0.15 < cross < 0.35
    pts = sc["falsifiability_sweep"]["points"]
    assert pts[0]["winner"] == "everett"
    assert pts[-1]["winner"] == "grw"


def test_phase7_suite_and_counterfactuals() -> None:
    p7 = run_phase7_suite()
    cf7 = run_phase7_counterfactuals(p7)

    assert cf7["balanced_winner"] == "everett"
    assert cf7["popper_winner"] == "grw"
    assert cf7["superdeterminism_tsirelson_M"] == pytest.approx(math.sqrt(2.0) - 1.0, abs=1e-4)
    assert "balanced_scientific" in cf7["causal_statement"]
    assert len(p7["scorecard"]["criteria"]) == 7
