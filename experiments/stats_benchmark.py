"""Multi-seed statistical benchmark for Phase 1A and Phase 2."""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
from scipy import stats

from experiments.phase1_born_betting import run_phase1a_arm
from experiments.phase2_pointer_darwinism import run_phase2_experiment


def _summarize(values: Sequence[float]) -> dict[str, Any]:
    """Compute mean, sample std, and 95% t-interval for a list of scalar observations."""
    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    if n > 1 and std > 0.0:
        t_crit = float(stats.t.ppf(0.975, df=n - 1))
        half_width = t_crit * (std / math.sqrt(n))
    else:
        half_width = 0.0
    return {
        "mean": mean,
        "std": std,
        "ci95_low": mean - half_width,
        "ci95_high": mean + half_width,
        "values": [float(v) for v in arr.tolist()],
    }


def _welch_p(a: Sequence[float], b: Sequence[float]) -> float:
    """Two-sided Welch's t-test p-value."""
    _, p_val = stats.ttest_ind(
        np.asarray(a, dtype=np.float64),
        np.asarray(b, dtype=np.float64),
        equal_var=False,
    )
    if math.isnan(float(p_val)):
        return 1.0
    return float(p_val)


def run_multiseed_benchmark(
    seeds: Sequence[int] = (11, 22, 33, 42, 55),
) -> dict[str, Any]:
    """Run Phase 1A and Phase 2 across multiple seeds with 95% CIs and Welch t-tests."""
    seed_list = [int(s) for s in seeds]

    # Phase 1A: Born-rule betting MSE across 5 arms
    p1_arms: dict[str, list[float]] = {
        "naive_branch_counting": [],
        "zurek_envariance": [],
        "deutsch_wallace": [],
        "deutsch_wallace_no_diachronic": [],
        "copenhagen_baseline": [],
    }
    for s in seed_list:
        p1_arms["naive_branch_counting"].append(
            float(run_phase1a_arm("naive_branch_counting", seed=s, n_gens=120)["mse_vs_born"])
        )
        p1_arms["zurek_envariance"].append(
            float(run_phase1a_arm("zurek_envariance", seed=s, n_gens=120)["mse_vs_born"])
        )
        p1_arms["deutsch_wallace"].append(
            float(
                run_phase1a_arm(
                    "deutsch_wallace",
                    use_symmetry=True,
                    use_diachronic=True,
                    seed=s,
                    n_gens=120,
                )["mse_vs_born"]
            )
        )
        p1_arms["deutsch_wallace_no_diachronic"].append(
            float(
                run_phase1a_arm(
                    "deutsch_wallace",
                    use_symmetry=True,
                    use_diachronic=False,
                    seed=s,
                    n_gens=120,
                )["mse_vs_born"]
            )
        )
        p1_arms["copenhagen_baseline"].append(
            float(run_phase1a_arm("copenhagen_baseline", seed=s, n_gens=120)["mse_vs_born"])
        )

    naive_vs_zurek_p = _welch_p(
        p1_arms["naive_branch_counting"], p1_arms["zurek_envariance"]
    )
    naive_vs_dw_p = _welch_p(
        p1_arms["naive_branch_counting"], p1_arms["deutsch_wallace"]
    )

    # Phase 2: Pointer-axis alignment across 3 conditions
    p2_conditions: dict[str, list[float]] = {
        "g_0.0": [],
        "g_pi_4": [],
        "rotated_axis": [],
    }
    for s in seed_list:
        p2_conditions["g_0.0"].append(
            float(
                run_phase2_experiment(
                    n_true=(1.0, 1.0, 1.0), g=0.0, n_steps=180, seed=s
                )["axis_alignment"]
            )
        )
        p2_conditions["g_pi_4"].append(
            float(
                run_phase2_experiment(
                    n_true=(1.0, 1.0, 1.0), g=math.pi / 4.0, n_steps=180, seed=s
                )["axis_alignment"]
            )
        )
        p2_conditions["rotated_axis"].append(
            float(
                run_phase2_experiment(
                    n_true=(2.0, -1.0, 0.3), g=math.pi / 4.0, n_steps=180, seed=s
                )["axis_alignment"]
            )
        )

    return {
        "seeds": seed_list,
        "phase1a": {
            "arms": {name: _summarize(vals) for name, vals in p1_arms.items()},
            "naive_vs_zurek_p": naive_vs_zurek_p,
            "naive_vs_dw_p": naive_vs_dw_p,
        },
        "phase2": {name: _summarize(vals) for name, vals in p2_conditions.items()},
        "naive_vs_zurek_p": naive_vs_zurek_p,
        "naive_vs_dw_p": naive_vs_dw_p,
    }
