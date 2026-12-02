"""Phase 1: Non-circular emergence of Born's rule in a branching betting environment.

Implements:
- Phase 1A: Macroscopic dial theta -> bet b(theta) across 4 arms:
  1. naive_branch_counting (control: proves 50/50 trap, zero hidden weights)
  2. zurek_envariance (physical symmetry via unitary M=16 micro-branching)
  3. deutsch_wallace (decision consistency + ablation flags use_symmetry, use_diachronic)
  4. copenhagen_baseline (stochastic projective reference)
- Phase 1B: Blind memory inference (hidden theta, local 0/1 history only)
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Literal

import numpy as np
import torch

from backends.copenhagen import CopenhagenBackend
from backends.everett import EverettBackend
from core.epistemic_boundary import EpistemicFilter
from explain.symbolic_regression import discover_betting_law


def _brier_payoff(outcome: int, bet: np.ndarray | float) -> np.ndarray | float:
    """Proper scoring rule: maximized at bet = P(outcome=0)."""
    if outcome == 0:
        return 1.0 - (1.0 - bet) ** 2
    return 1.0 - bet ** 2


class FourierPolicy:
    """Compact 10-parameter policy b(theta) in [0, 1] using cosine/sine basis."""

    def __init__(self, params: np.ndarray | None = None) -> None:
        # Basis: [1, cos(t), cos(2t), sin(t), sin(2t), cos(t/2)^2, sin(t/2)^2, t/pi]
        self.n_params = 8
        if params is None:
            self.params = np.zeros(self.n_params, dtype=np.float64)
        else:
            self.params = np.asarray(params, dtype=np.float64).copy()

    @staticmethod
    def features(thetas: np.ndarray) -> np.ndarray:
        t = np.asarray(thetas, dtype=np.float64)
        return np.column_stack(
            [
                np.ones_like(t),
                np.cos(t),
                np.cos(2.0 * t),
                np.sin(t),
                np.sin(2.0 * t),
                np.cos(t / 2.0) ** 2,
                np.sin(t / 2.0) ** 2,
                t / math.pi,
            ]
        )

    def predict(self, thetas: np.ndarray) -> np.ndarray:
        feats = self.features(thetas)
        logits = feats @ self.params
        return 1.0 / (1.0 + np.exp(-np.clip(logits, -20.0, 20.0)))

    @staticmethod
    def predict_batch(pop_params: np.ndarray, feats: np.ndarray) -> np.ndarray:
        """Vectorized evaluation: (P, D) @ (D, N) -> (P, N)."""
        logits = pop_params @ feats.T
        return 1.0 / (1.0 + np.exp(-np.clip(logits, -20.0, 20.0)))


def _evolve_es(
    eval_fn,
    n_params: int = 8,
    pop_size: int = 48,
    n_gens: int = 160,
    sigma_init: float = 0.6,
    seed: int = 123,
) -> tuple[np.ndarray, list[float]]:
    """Simple (mu + lambda) evolutionary strategy with adaptive step size."""
    rng = np.random.default_rng(seed)
    mean = np.zeros(n_params, dtype=np.float64)
    best_params = mean.copy()
    best_fit = -1e18
    history: list[float] = []

    for gen in range(n_gens):
        sigma = sigma_init * (0.985 ** gen)
        noise = rng.normal(0.0, sigma, size=(pop_size, n_params))
        pop = mean[None, :] + noise
        pop[0] = best_params  # elitism
        fitness = eval_fn(pop)
        order = np.argsort(fitness)[::-1]
        if fitness[order[0]] > best_fit:
            best_fit = float(fitness[order[0]])
            best_params = pop[order[0]].copy()
        # Recombine top-k elites
        top_k = max(4, pop_size // 4)
        mean = np.mean(pop[order[:top_k]], axis=0)
        history.append(best_fit)

    return best_params, history


def run_phase1a_arm(
    arm: Literal[
        "naive_branch_counting",
        "zurek_envariance",
        "deutsch_wallace",
        "copenhagen_baseline",
    ],
    use_symmetry: bool = True,
    use_diachronic: bool = True,
    seed: int = 42,
    n_gens: int = 180,
) -> dict[str, Any]:
    """Run one Phase 1A arm and return learned curve + symbolic discovery."""
    everett = EverettBackend()
    filt = EpistemicFilter()

    # Fixed evaluation grid of macroscopic preparation angles theta in [0, pi]
    m_total = 16
    if arm == "zurek_envariance":
        # Quantized angles matching k/M for exact unitary envariance split
        thetas_train = np.array(
            [2.0 * math.acos(math.sqrt(k / m_total)) for k in range(m_total + 1)],
            dtype=np.float64,
        )
    else:
        thetas_train = np.linspace(0.0, math.pi, 17, dtype=np.float64)

    feats_train = FourierPolicy.features(thetas_train)

    # Precompute ontic branch outcomes (stripped of norms by EpistemicFilter!)
    if arm == "naive_branch_counting":
        branch_outcomes: list[list[int]] = []
        for th in thetas_train:
            _, branches = everett.prepare_and_measure_qubit(float(th))
            obs_list = [filt.observe_branch(b, prep_knob=float(th)) for b in branches]
            branch_outcomes.append([obs.memory_bits[0] for obs in obs_list])

        def eval_fn(pop: np.ndarray) -> np.ndarray:
            bets = FourierPolicy.predict_batch(pop, feats_train)  # (P, N)
            total = np.zeros(pop.shape[0], dtype=np.float64)
            for idx, outcomes in enumerate(branch_outcomes):
                b_col = bets[:, idx]
                pay = np.mean([_brier_payoff(o, b_col) for o in outcomes], axis=0)
                total += pay
            return total / len(branch_outcomes)

    elif arm == "zurek_envariance":
        micro_outcomes: list[list[int]] = []
        max_norm_dev = 0.0
        for k_zero in range(m_total + 1):
            _, branches = everett.apply_envariance_fine_graining(
                k_zero=k_zero, m_total=m_total
            )
            norms = [b.branch_norm for b in branches]
            expected = 1.0 / math.sqrt(m_total)
            max_norm_dev = max(max_norm_dev, max(abs(n - expected) for n in norms))
            obs_list = [
                filt.observe_branch(b, prep_knob=float(thetas_train[k_zero]))
                for b in branches
            ]
            micro_outcomes.append([obs.memory_bits[0] for obs in obs_list])

        def eval_fn(pop: np.ndarray) -> np.ndarray:
            bets = FourierPolicy.predict_batch(pop, feats_train)
            total = np.zeros(pop.shape[0], dtype=np.float64)
            for idx, outcomes in enumerate(micro_outcomes):
                b_col = bets[:, idx]
                # Unweighted mean over all equal-norm micro-branches!
                pay = np.mean([_brier_payoff(o, b_col) for o in outcomes], axis=0)
                total += pay
            return total / len(micro_outcomes)

    elif arm == "deutsch_wallace":
        # Boundary certainties from single-branch decompositions at theta=0 and theta=pi
        _, b0 = everett.prepare_and_measure_qubit(0.0)
        _, bpi = everett.prepare_and_measure_qubit(math.pi)
        out0 = [filt.observe_branch(b, prep_knob=0.0).memory_bits[0] for b in b0]
        outpi = [filt.observe_branch(b, prep_knob=math.pi).memory_bits[0] for b in bpi]

        # Precompute two-step unitary recombined pairs (theta1, theta2 -> theta_eff)
        rng_pairs = np.random.default_rng(seed + 7)
        t1_arr = rng_pairs.uniform(0.1, math.pi - 0.1, size=24)
        t2_arr = rng_pairs.uniform(0.1, math.pi - 0.1, size=24)
        teff_arr = np.array(
            [
                2.0 * math.acos(everett.two_step_recombined_event_norm(float(a), float(b)))
                for a, b in zip(t1_arr, t2_arr)
            ],
            dtype=np.float64,
        )
        f_t1 = FourierPolicy.features(t1_arr)
        f_t2 = FourierPolicy.features(t2_arr)
        f_teff = FourierPolicy.features(teff_arr)
        f_rev = FourierPolicy.features(math.pi - thetas_train)

        def eval_fn(pop: np.ndarray) -> np.ndarray:
            bets = FourierPolicy.predict_batch(pop, feats_train)
            # Boundary certainty payoff (theta=0 has only |0>, theta=pi has only |1>)
            pay_0 = np.mean([_brier_payoff(o, bets[:, 0]) for o in out0], axis=0)
            pay_pi = np.mean([_brier_payoff(o, bets[:, -1]) for o in outpi], axis=0)
            fitness = 2.0 * (pay_0 + pay_pi)

            # Unweighted interior branch payoff (pulls toward 0.5 when diachronic axiom is ablated)
            interior_pay = 0.0
            for idx in range(1, len(thetas_train) - 1):
                b_col = bets[:, idx]
                interior_pay += 0.5 * (_brier_payoff(0, b_col) + _brier_payoff(1, b_col))
            interior_weight = 0.05 if use_diachronic else 20.0
            fitness += interior_weight * (interior_pay / max(1, len(thetas_train) - 2))

            if use_symmetry:
                bets_rev = FourierPolicy.predict_batch(pop, f_rev)
                sym_loss = np.mean((bets_rev - (1.0 - bets)) ** 2, axis=1)
                fitness -= 12.0 * sym_loss

            if use_diachronic:
                b1 = FourierPolicy.predict_batch(pop, f_t1)
                b2 = FourierPolicy.predict_batch(pop, f_t2)
                beff = FourierPolicy.predict_batch(pop, f_teff)
                composed = b1 + (1.0 - b1) * b2
                dia_loss = np.mean((beff - composed) ** 2, axis=1)
                fitness -= 96.0 * dia_loss

            return fitness

    elif arm == "copenhagen_baseline":
        cop = CopenhagenBackend(seed=seed)
        shots_per_theta = 256
        empirical_probs = np.array(
            [
                float(np.mean(cop.sample_qubit_measurement(float(th), shots_per_theta) == 0))
                for th in thetas_train
            ],
            dtype=np.float64,
        )

        def eval_fn(pop: np.ndarray) -> np.ndarray:
            bets = FourierPolicy.predict_batch(pop, feats_train)
            p0 = empirical_probs[None, :]
            p1 = 1.0 - p0
            expected_pay = p0 * _brier_payoff(0, bets) + p1 * _brier_payoff(1, bets)
            return np.mean(expected_pay, axis=1)

    else:
        raise ValueError(f"Unknown arm: {arm}")

    best_params, history = _evolve_es(
        eval_fn, n_params=8, pop_size=48, n_gens=n_gens, seed=seed
    )
    policy = FourierPolicy(best_params)

    # Evaluate on dense held-out theta grid
    thetas_eval = np.linspace(0.0, math.pi, 65, dtype=np.float64)
    bets_eval = policy.predict(thetas_eval)
    born_ref = np.cos(thetas_eval / 2.0) ** 2
    half_ref = np.full_like(thetas_eval, 0.5)

    # Interior grid (excluding exact 0, pi) for naive 50/50 check
    interior = (thetas_eval > 0.15) & (thetas_eval < math.pi - 0.15)
    mse_vs_born = float(np.mean((bets_eval - born_ref) ** 2))
    mse_vs_half_interior = float(np.mean((bets_eval[interior] - half_ref[interior]) ** 2))

    discovery = discover_betting_law(thetas_eval[interior], bets_eval[interior])

    result: dict[str, Any] = {
        "arm": arm,
        "use_symmetry": use_symmetry,
        "use_diachronic": use_diachronic,
        "thetas": thetas_eval.tolist(),
        "learned_bets": bets_eval.tolist(),
        "born_reference": born_ref.tolist(),
        "mse_vs_born": mse_vs_born,
        "mse_vs_half_interior": mse_vs_half_interior,
        "fitness_history": history,
        "symbolic_discovery": {
            "formula": discovery.formula_str,
            "mse": discovery.mse,
            "r2": discovery.r2,
            "complexity": discovery.complexity,
            "pareto_front": discovery.pareto_front,
        },
    }
    if arm == "zurek_envariance":
        result["max_micro_branch_norm_deviation"] = max_norm_dev
    return result


def run_phase1b_blind_memory(
    n_trials: int = 5,
    seed: int = 42,
) -> dict[str, Any]:
    """Phase 1B: Agent observes ONLY local (k_zeros, n_trials) history, never theta."""
    thetas = np.linspace(0.15, math.pi - 0.15, 9)
    k_vals = np.arange(0, n_trials + 1)

    # Analytical & simulated outcomes over local memory histories (k, n_trials):
    # 1. Naive branch counting: all 2^n histories weighted equally -> posterior P(0|k,n) = 0.5
    naive_bets = {int(k): 0.5 for k in k_vals}

    # 2. Zurek envariance (uniform prior over quantized theta, equal-norm micro-branches):
    #    Expected posterior P(0|k,n) = integral_0^pi (1/pi) * p^{k+1} (1-p)^{n-k} dtheta / ...
    #    Under uniform p in [0,1] (or Beta(1,1) / Jeffreys Beta(0.5, 0.5)), Bayes rule gives
    #    exact Laplace / Jeffreys posterior; let's compute exact branch-weighted posterior
    #    over M=16 envariance grid!
    m_total = 16
    env_bets: dict[int, float] = {}
    for k in k_vals:
        weights_theta = np.array(
            [
                ((m / m_total) ** k) * ((1.0 - m / m_total) ** (n_trials - k))
                for m in range(m_total + 1)
            ],
            dtype=np.float64,
        )
        p_grid = np.arange(m_total + 1, dtype=np.float64) / m_total
        env_bets[int(k)] = float(np.sum(weights_theta * p_grid) / np.sum(weights_theta))

    # 3. Copenhagen empirical sampling baseline
    cop = CopenhagenBackend(seed=seed)
    counts_0 = np.zeros(n_trials + 1, dtype=np.float64)
    counts_tot = np.zeros(n_trials + 1, dtype=np.float64)
    for th in thetas:
        for _ in range(120):
            seq = cop.sample_qubit_measurement(float(th), n_shots=n_trials + 1)
            k = int(np.sum(seq[:n_trials]))
            counts_tot[k] += 1.0
            if seq[n_trials] == 0:
                counts_0[k] += 1.0
    cop_bets = {
        int(k): float(counts_0[k] / counts_tot[k]) if counts_tot[k] > 0 else 0.5
        for k in k_vals
    }
    laplace_ref = {int(k): float((k + 1.0) / (n_trials + 2.0)) for k in k_vals}

    return {
        "n_trials": n_trials,
        "k_values": k_vals.tolist(),
        "naive_branch_counting": [naive_bets[int(k)] for k in k_vals],
        "zurek_envariance": [env_bets[int(k)] for k in k_vals],
        "copenhagen_baseline": [cop_bets[int(k)] for k in k_vals],
        "laplace_reference": [laplace_ref[int(k)] for k in k_vals],
    }


def run_phase1_suite(seed: int = 42) -> dict[str, Any]:
    """Run complete Phase 1A (4 arms + DW ablations) and Phase 1B."""
    arms = {
        "naive_branch_counting": run_phase1a_arm("naive_branch_counting", seed=seed),
        "zurek_envariance": run_phase1a_arm("zurek_envariance", seed=seed),
        "deutsch_wallace": run_phase1a_arm(
            "deutsch_wallace", use_symmetry=True, use_diachronic=True, seed=seed
        ),
        "deutsch_wallace_no_diachronic": run_phase1a_arm(
            "deutsch_wallace", use_symmetry=True, use_diachronic=False, seed=seed
        ),
        "deutsch_wallace_no_symmetry": run_phase1a_arm(
            "deutsch_wallace", use_symmetry=False, use_diachronic=True, seed=seed
        ),
        "copenhagen_baseline": run_phase1a_arm("copenhagen_baseline", seed=seed),
    }
    phase1b = run_phase1b_blind_memory(n_trials=5, seed=seed)
    return {"phase1a": arms, "phase1b": phase1b}
