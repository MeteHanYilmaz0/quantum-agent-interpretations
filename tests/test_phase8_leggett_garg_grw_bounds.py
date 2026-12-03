"""Tests for Phase 8: Leggett-Garg temporal macrorealism and real-world GRW/CSL bounds."""

from __future__ import annotations

import math

import pytest

from experiments.phase8_leggett_garg_grw_bounds import run_phase8_suite
from explain.counterfactual import run_phase8_counterfactuals


def test_leggett_garg_agent_discovers_luders_bound() -> None:
    p8 = run_phase8_suite()
    lg = p8["leggett_garg"]
    assert lg["learned_K3"] == pytest.approx(1.5, abs=1e-3)
    assert lg["learned_tau"] == pytest.approx(math.pi / 3.0, abs=2e-2)
    assert lg["classical_bound"] == 1.0
    assert lg["luders_bound"] == 1.5


def test_grw_leggett_garg_critical_scale() -> None:
    p8 = run_phase8_suite()
    lg = p8["leggett_garg"]
    assert lg["N_LG_critical"] == pytest.approx(5.9564, abs=1e-2)
    assert lg["first_discrete_crossing_N"] == 6


def test_real_world_grw_bounds_rule_out_adler_preserve_grw1986() -> None:
    p8 = run_phase8_suite()
    ex = p8["grw_exclusion"]
    assert ex["benchmarks"]["adler_2007"]["survived"] is False
    assert len(ex["benchmarks"]["adler_2007"]["excluded_by"]) >= 2
    assert ex["benchmarks"]["grw_1986"]["survived"] is True
    assert ex["benchmarks"]["grw_1986"]["excluded_by"] == []
    assert 0.05 < ex["surviving_fraction"] < 0.50


def test_post_phase8_bayesian_crossover_shifts_upward() -> None:
    p8 = run_phase8_suite()
    bu = p8["bayesian_update"]
    assert bu["post_phase8_crossover"] > bu["pre_phase8_crossover"]
    assert bu["grw_fit_post"] < bu["grw_fit_pre"]
    assert bu["profiles"]["balanced_scientific"]["winner"] == "everett"
    assert bu["profiles"]["strict_falsifiability_popper"]["winner"] == "grw"


def test_phase8_suite_and_counterfactuals() -> None:
    p8 = run_phase8_suite()
    cf8 = run_phase8_counterfactuals(p8)
    assert cf8["learned_K3"] == pytest.approx(1.5, abs=1e-3)
    assert cf8["adler_2007_survived"] is False
    assert cf8["grw_1986_survived"] is True
    assert cf8["post_phase8_crossover"] > cf8["pre_phase8_crossover"]
    assert "Adler 2007" in cf8["causal_statement"]
