"""Tests for Bohmian trajectories, QBism SIC/Active Inference, and multiseed stats."""

from __future__ import annotations

import math

import numpy as np

from backends.bohm import BohmBackend, gaussian_slit_wavepacket
from backends.qbism import (
    SIC_VECTORS,
    bloch_to_sic_probs,
    run_active_inference_demo,
    sic_probs_to_bloch,
    urgleichung_predict,
)
from experiments.stats_benchmark import run_multiseed_benchmark


def test_bohm_double_slit_non_crossing_and_visibility() -> None:
    psi0, dpsi0 = gaussian_slit_wavepacket(0.0, t=0.0, x0=0.0, sigma0=0.5)
    assert abs(psi0) > 0.5
    assert abs(dpsi0) < 1e-12

    coherent = BohmBackend.simulate_double_slit_trajectories(
        detector_overlap=1.0, phase_shift=0.0
    )
    assert coherent["non_crossing_verified"] is True
    assert len(coherent["times"]) == 40
    assert len(coherent["trajectories"]) == 24
    assert len(coherent["trajectories"][0]) == 40
    assert coherent["visibility"] > 0.90

    which_way = BohmBackend.simulate_double_slit_trajectories(
        detector_overlap=0.0, phase_shift=0.0
    )
    assert which_way["non_crossing_verified"] is True
    assert which_way["visibility"] < 0.05

    inverted = BohmBackend.simulate_double_slit_trajectories(
        detector_overlap=1.0, phase_shift=math.pi
    )
    assert inverted["visibility"] > 0.90
    mid_idx = len(coherent["x_grid"]) // 2
    assert inverted["screen_density"][mid_idx] < 1e-6
    assert coherent["screen_density"][mid_idx] > inverted["screen_density"][mid_idx]


def test_qbism_sic_roundtrip_urgleichung_and_active_inference() -> None:
    assert SIC_VECTORS.shape == (4, 3)
    test_vectors = [
        np.array([0.0, 0.0, 1.0]),
        np.array([1.0, 0.0, 0.0]),
        np.array([0.0, -1.0, 0.0]),
        np.array([0.4, -0.3, 0.5]),
    ]
    for r in test_vectors:
        p = bloch_to_sic_probs(r)
        assert abs(float(np.sum(p)) - 1.0) < 1e-12
        assert np.all(p >= 0.0)
        r_rec = sic_probs_to_bloch(p)
        assert float(np.linalg.norm(r_rec - r)) < 1e-12

        m = np.array([1.0, -1.0, 2.0])
        m = m / np.linalg.norm(m)
        q_urg = urgleichung_predict(p, m)
        q_born = float(0.5 * (1.0 + np.dot(r, m)))
        assert abs(q_urg - q_born) < 1e-12

    demo = run_active_inference_demo(true_bloch=(0.0, 0.0, 1.0), n_steps=8, seed=42)
    assert len(demo["steps"]) == 8
    assert demo["final_entropy"] < demo["initial_entropy"]
    assert demo["urgleichung_max_error"] < 1e-12
    assert demo["dutch_book_urgleichung_margin"] < 1e-12
    assert demo["dutch_book_violated_margin"] > 0.1
    assert abs(sum(demo["final_sic_probs"]) - 1.0) < 1e-12


def test_multiseed_stats_benchmark() -> None:
    res = run_multiseed_benchmark(seeds=(11, 22, 33, 42, 55))
    assert res["naive_vs_zurek_p"] < 0.01
    assert res["naive_vs_dw_p"] < 0.01

    p1_arms = res["phase1a"]["arms"]
    for arm_stats in p1_arms.values():
        assert arm_stats["ci95_low"] <= arm_stats["mean"] <= arm_stats["ci95_high"]

    assert p1_arms["zurek_envariance"]["mean"] < p1_arms["naive_branch_counting"]["mean"]
    assert p1_arms["deutsch_wallace"]["mean"] < p1_arms["naive_branch_counting"]["mean"]

    p2 = res["phase2"]
    assert p2["g_pi_4"]["mean"] > 0.95
    assert p2["rotated_axis"]["mean"] > 0.95
