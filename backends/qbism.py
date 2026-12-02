"""QBism (Quantum Bayesianism) backend: personalist agent belief tables, no shared psi."""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from backends.base import InterpretationCapabilities


# 4 regular-tetrahedron Bloch vectors defining a qubit SIC-POVM: E_k = (I + v_k . sigma)/4
SIC_VECTORS: np.ndarray = np.array(
    [
        [0.0, 0.0, 1.0],
        [2.0 * math.sqrt(2.0) / 3.0, 0.0, -1.0 / 3.0],
        [-math.sqrt(2.0) / 3.0, math.sqrt(6.0) / 3.0, -1.0 / 3.0],
        [-math.sqrt(2.0) / 3.0, -math.sqrt(6.0) / 3.0, -1.0 / 3.0],
    ],
    dtype=np.float64,
)


def bloch_to_sic_probs(r: Sequence[float] | np.ndarray) -> np.ndarray:
    """Map a qubit Bloch vector r (||r|| <= 1) to its 4-outcome SIC-POVM probability vector."""
    r_arr = np.asarray(r, dtype=np.float64).reshape(3)
    return 0.25 * (1.0 + SIC_VECTORS @ r_arr)


def sic_probs_to_bloch(p: Sequence[float] | np.ndarray) -> np.ndarray:
    """Invert 4-outcome SIC-POVM probabilities back to the qubit Bloch vector r."""
    p_arr = np.asarray(p, dtype=np.float64).reshape(4)
    return 3.0 * (SIC_VECTORS.T @ p_arr)


def urgleichung_predict(
    p_sic: Sequence[float] | np.ndarray,
    measurement_bloch: Sequence[float] | np.ndarray,
) -> float:
    """QBism Urgleichung: predict P(outcome=0 | m) directly from SIC probabilities p_sic."""
    p_arr = np.asarray(p_sic, dtype=np.float64).reshape(4)
    m = np.asarray(measurement_bloch, dtype=np.float64).reshape(3)
    norm = float(np.linalg.norm(m))
    if norm > 1e-12:
        m = m / norm
    # Conditional probability r(0 | k) = Tr(Pi_0^m Pi_k) = (1 + m . v_k) / 2
    r_cond = 0.5 * (1.0 + SIC_VECTORS @ m)
    q0 = float(np.sum((3.0 * p_arr - 0.5) * r_cond))
    return float(np.clip(q0, 0.0, 1.0))


class QBismActiveInferenceAgent:
    """Active-inference QBist agent selecting measurements via Expected Free Energy."""

    def __init__(self, n_hypotheses: int = 26, seed: int = 42) -> None:
        self.rng = np.random.default_rng(seed)
        # Cardinal +/-x, +/-y, +/-z plus Fibonacci sphere directions for clean coverage
        cardinals = np.array(
            [
                [1.0, 0.0, 0.0],
                [-1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
                [0.0, -1.0, 0.0],
                [0.0, 0.0, 1.0],
                [0.0, 0.0, -1.0],
            ],
            dtype=np.float64,
        )
        n_fib = max(0, n_hypotheses - len(cardinals))
        fib_vecs = []
        golden_angle = math.pi * (3.0 - math.sqrt(5.0))
        for i in range(n_fib):
            z = 1.0 - (2.0 * (i + 0.5)) / n_fib
            rad = math.sqrt(max(0.0, 1.0 - z * z))
            phi = golden_angle * i
            fib_vecs.append([math.cos(phi) * rad, math.sin(phi) * rad, z])
        self.hypotheses = (
            np.vstack([cardinals, np.asarray(fib_vecs, dtype=np.float64)])
            if fib_vecs
            else cardinals
        )
        self.belief = np.full(len(self.hypotheses), 1.0 / len(self.hypotheses), dtype=np.float64)
        self.hyp_sic = np.array([bloch_to_sic_probs(h) for h in self.hypotheses], dtype=np.float64)
        self.candidate_axes = np.array(
            [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
                [0.0, 0.0, 1.0],
                [1.0 / math.sqrt(2.0), 0.0, 1.0 / math.sqrt(2.0)],
                [0.0, 1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0)],
                [1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0), 0.0],
            ],
            dtype=np.float64,
        )

    @staticmethod
    def _binary_entropy(p: np.ndarray | float) -> np.ndarray | float:
        p_c = np.clip(p, 1e-15, 1.0 - 1e-15)
        return -(p_c * np.log(p_c) + (1.0 - p_c) * np.log(1.0 - p_c))

    def belief_entropy(self) -> float:
        b = np.clip(self.belief, 1e-15, 1.0)
        return float(-np.sum(b * np.log(b)))

    def marginal_sic_probs(self) -> np.ndarray:
        return self.belief @ self.hyp_sic

    def expected_free_energy(self, axis: np.ndarray) -> float:
        """Epistemic Expected Free Energy G(m) = -EIG(m) for measuring along `axis`."""
        q_h = np.array([urgleichung_predict(p_h, axis) for p_h in self.hyp_sic], dtype=np.float64)
        q_bar = float(np.dot(self.belief, q_h))
        h_marginal = float(self._binary_entropy(q_bar))
        h_cond = float(np.dot(self.belief, self._binary_entropy(q_h)))
        eig = h_marginal - h_cond
        return -eig

    def select_measurement_axis(self) -> tuple[np.ndarray, float]:
        efes = [self.expected_free_energy(ax) for ax in self.candidate_axes]
        best_idx = int(np.argmin(efes))
        return self.candidate_axes[best_idx].copy(), float(efes[best_idx])

    def update(self, axis: np.ndarray, outcome: int) -> None:
        q0 = np.array([urgleichung_predict(p_h, axis) for p_h in self.hyp_sic], dtype=np.float64)
        lik = q0 if outcome == 0 else (1.0 - q0)
        post = self.belief * np.clip(lik, 1e-12, 1.0)
        total = float(np.sum(post))
        self.belief = post / total if total > 1e-15 else np.full_like(self.belief, 1.0 / len(self.belief))


class QBismBackend:
    """Purely epistemic, single-agent personalist quantum probability backend."""

    name: str = "qbism"
    supports_branching: bool = False
    is_stochastic: bool = True

    def __init__(self, seed: int = 42) -> None:
        self.rng = np.random.default_rng(seed)
        # Personal belief state over qubit outcomes (Bloch vector)
        self.personal_beliefs: dict[str, np.ndarray] = {}

    def capabilities(self) -> InterpretationCapabilities:
        return InterpretationCapabilities(
            name=self.name,
            supports_branching=False,
            is_stochastic=True,
            allows_inter_agent_fact_pasting=False,
        )

    def set_agent_prior(self, agent_id: str, bloch_vec: np.ndarray) -> None:
        self.personal_beliefs[agent_id] = np.asarray(bloch_vec, dtype=np.float64)

    def urgleichung_update(self, prior_z: float, likelihood_0: float) -> float:
        """QBist Bayesian belief update over binary SIC/Z outcome."""
        num = prior_z * likelihood_0
        den = num + (1.0 - prior_z) * (1.0 - likelihood_0)
        return float(num / den) if den > 1e-12 else 0.5

    def wigner_personal_prediction(self, gamma: float) -> dict[str, float | bool]:
        """Wigner's personal gambling commitment for Phi+ without pasting Friend's fact."""
        return {
            "p_phi_plus": 1.0 - 0.5 * float(gamma),
            "allows_inter_agent_fact_pasting": False,
        }


def run_active_inference_demo(
    true_bloch: Sequence[float] = (0.0, 0.0, 1.0),
    n_steps: int = 8,
    seed: int = 42,
) -> dict[str, object]:
    """Run QBist SIC-POVM Active Inference + Urgleichung & Dutch-book verification."""
    r_true = np.asarray(true_bloch, dtype=np.float64).reshape(3)
    norm = float(np.linalg.norm(r_true))
    if norm > 1.0:
        r_true = r_true / norm

    agent = QBismActiveInferenceAgent(seed=seed)
    rng = np.random.default_rng(seed)
    initial_entropy = agent.belief_entropy()
    steps: list[dict[str, object]] = []
    urgleichung_max_error = 0.0

    for step in range(n_steps):
        axis, efe = agent.select_measurement_axis()
        p_sic = agent.marginal_sic_probs()
        q_urg = urgleichung_predict(p_sic, axis)
        r_est = sic_probs_to_bloch(p_sic)
        q_born = float(0.5 * (1.0 + np.dot(r_est, axis)))
        urgleichung_max_error = max(urgleichung_max_error, abs(q_urg - q_born))

        p_true_0 = float(np.clip(0.5 * (1.0 + np.dot(r_true, axis)), 0.0, 1.0))
        outcome = int(rng.random() >= p_true_0)
        agent.update(axis, outcome)

        steps.append(
            {
                "step": step + 1,
                "axis": [float(v) for v in axis.tolist()],
                "efe": float(efe),
                "predicted_p0": float(q_urg),
                "outcome": outcome,
                "entropy": agent.belief_entropy(),
            }
        )

    final_sic = agent.marginal_sic_probs()
    test_axis = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    q_star = urgleichung_predict(final_sic, test_axis)
    # Operator identity Pi_0^m = sum_k (3 r(0|k) - 1) E_k -> Dutch book margin = |q - q_star|
    r_cond = 0.5 * (1.0 + SIC_VECTORS @ test_axis)
    coeffs = 3.0 * r_cond - 1.0
    implied_price = float(np.dot(coeffs, final_sic))
    dutch_book_urgleichung_margin = float(abs(q_star - implied_price))

    q_violated = float(q_star - 0.25 if q_star >= 0.5 else q_star + 0.25)
    dutch_book_violated_margin = float(abs(q_violated - implied_price))

    return {
        "steps": steps,
        "initial_entropy": float(initial_entropy),
        "final_entropy": float(agent.belief_entropy()),
        "urgleichung_max_error": float(urgleichung_max_error),
        "dutch_book_urgleichung_margin": dutch_book_urgleichung_margin,
        "dutch_book_violated_margin": dutch_book_violated_margin,
        "final_sic_probs": [float(v) for v in final_sic.tolist()],
    }
