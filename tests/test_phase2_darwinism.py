"""Phase 2 tests: Quantum Darwinism plateau and Information Bottleneck pointer discovery."""

import math

from experiments.phase2_pointer_darwinism import run_phase2_experiment
from explain.spectral_alignment import compute_darwinism_curve


def test_quantum_darwinism_redundancy_plateau():
    curve = compute_darwinism_curve(n_true=(1.0, 1.0, 1.0), g=math.pi / 4.0, k_env=6)
    # Fragment size 0 -> 0 bits; fragment size 1..5 -> ~1.0 bit redundancy plateau
    assert curve[0]["mutual_info_bits"] < 1e-9
    assert abs(curve[1]["mutual_info_bits"] - 1.0) < 1e-6
    assert abs(curve[3]["mutual_info_bits"] - 1.0) < 1e-6


def test_ib_world_model_discovers_arbitrary_pointer_axis():
    res_g0 = run_phase2_experiment(n_true=(1.0, 1.0, 1.0), g=0.0, seed=42)
    assert res_g0["latent_r2"] < 0.2

    res_gmax = run_phase2_experiment(n_true=(1.0, 1.0, 1.0), g=math.pi / 4.0, seed=42)
    assert res_gmax["axis_alignment"] > 0.93
    assert res_gmax["pointer_state_fidelity"] > 0.96

    res_rot = run_phase2_experiment(n_true=(2.0, -1.0, 0.3), g=math.pi / 4.0, seed=43)
    assert res_rot["axis_alignment"] > 0.93
