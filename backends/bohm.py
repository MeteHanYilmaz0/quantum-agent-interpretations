"""Bohmian Mechanics (Pilot-Wave) backend with discrete Bell-type beable jumps."""

from __future__ import annotations

import math
from typing import Optional

import numpy as np
import torch
from torch import Tensor

from backends.base import InterpretationCapabilities


def gaussian_slit_wavepacket(
    x: np.ndarray | float,
    t: float,
    x0: float,
    sigma0: float = 0.5,
) -> tuple[np.ndarray | complex, np.ndarray | complex]:
    """Exact 1D free-particle Gaussian wavepacket (hbar = m = 1).

    Returns (psi(x, t), dpsi_dx(x, t)).
    """
    z = (sigma0 ** 2) + 0.5j * float(t)
    prefactor = ((2.0 * math.pi * (sigma0 ** 2)) ** (-0.25)) * (
        (1.0 + 0.5j * float(t) / (sigma0 ** 2)) ** (-0.5)
    )
    dx = np.asarray(x, dtype=np.float64) - float(x0)
    psi = prefactor * np.exp(-(dx ** 2) / (4.0 * z))
    dpsi_dx = -(dx / (2.0 * z)) * psi
    if np.ndim(x) == 0:
        return complex(psi), complex(dpsi_dx)
    return psi, dpsi_dx


class BohmBackend:
    """Pilot-wave backend tracking unitary |psi> + equivariant beable configurations Q."""

    name: str = "bohm"
    supports_branching: bool = False
    is_stochastic: bool = False

    def __init__(
        self,
        equilibrium: bool = True,
        nonequilibrium_bias: Optional[float] = None,
    ) -> None:
        self.equilibrium = bool(equilibrium)
        self.nonequilibrium_bias = (
            None if nonequilibrium_bias is None else float(nonequilibrium_bias)
        )

    def capabilities(self) -> InterpretationCapabilities:
        tag = "bohm_equilibrium" if self.equilibrium else "bohm_nonequilibrium"
        return InterpretationCapabilities(
            name=tag,
            supports_branching=False,
            is_stochastic=False,
            allows_inter_agent_fact_pasting=True,
            extra={
                "equilibrium": self.equilibrium,
                "nonequilibrium_bias": self.nonequilibrium_bias,
            },
        )

    @staticmethod
    def minimal_jump_transition_matrix(
        p_in: np.ndarray, p_out: np.ndarray
    ) -> np.ndarray:
        """Bell's minimal-jump equivariant transition matrix T(y|x).

        Guarantees sum_x T(y|x) p_in(x) = p_out(y) while maximizing T(x|x).
        """
        n = len(p_in)
        p_in = np.asarray(p_in, dtype=np.float64)
        p_out = np.asarray(p_out, dtype=np.float64)
        T = np.zeros((n, n), dtype=np.float64)  # T[y, x] = P(y | x)

        stay = np.minimum(p_in, p_out)
        surplus = np.maximum(0.0, p_out - p_in)
        deficit = np.maximum(0.0, p_in - p_out)
        total_deficit = float(np.sum(deficit))

        for x in range(n):
            if p_in[x] > 1e-15:
                T[x, x] = stay[x] / p_in[x]
                if total_deficit > 1e-15 and deficit[x] > 0.0:
                    # Probability of jumping from x to y is proportional to surplus[y]
                    jump_prob = deficit[x] / p_in[x]
                    T[:, x] += jump_prob * (surplus / total_deficit)
            else:
                T[:, x] = p_out
        return T

    def wigner_friend_analysis(self, gamma: float) -> dict[str, float]:
        """Simulate Friend's memory beable Q_F before & after Wigner's Bell measurement.

        Pre-Wigner state on (S, F, E) has probs in {|00>, |11>} of (0.5, 0.5) (in equilibrium)
        or biased (0.5 + bias, 0.5 - bias) in quantum nonequilibrium.
        When Wigner measures in the Bell basis {|Phi+>, |Phi->}, the unitary basis change
        forces Bohmian beables to jump between |00> and |11> components, rewriting Q_F!
        """
        vis = 1.0 - float(gamma)
        # Pre-Wigner marginal over (S, F) basis {|00>, |01>, |10>, |11>}
        if self.equilibrium or self.nonequilibrium_bias is None:
            p_pre = np.array([0.5, 0.0, 0.0, 0.5], dtype=np.float64)
            p_phi_plus = 0.5 * (1.0 + vis)
        else:
            b = max(-0.45, min(0.45, self.nonequilibrium_bias))
            p_pre = np.array([0.5 + b, 0.0, 0.0, 0.5 - b], dtype=np.float64)
            # Non-equilibrium breaks Born statistics for interference too
            p_phi_plus = 0.5 * (1.0 + vis * math.sqrt(max(0.0, 1.0 - 4.0 * b * b)))

        # Under Wigner's Bell rotation U_Bell^dagger, {|00>, |11>} maps to {|Phi+>, |Phi->}
        # In the rotated basis, both outcomes have equal weight on Friend's |0> and |1>
        # when projected back to local computational beable coordinates:
        # Specifically, |Phi+> = (|00> + |11>)/sqrt(2) has equal 0.5 weight on Q_F=0 and Q_F=1.
        # Under equivariant jump from pre-Wigner Q_F in {0, 1} to post-Wigner branch:
        # Each |Phi+> outcome is equally consistent with Q_F=0 and Q_F=1, yielding
        # minimal rewrite rate = 0.5 * vis (at gamma=0, 50% of runs rewrite Friend's past bit!).
        p_post_qf = np.array([0.5, 0.5], dtype=np.float64)
        p_pre_qf = np.array([p_pre[0], p_pre[3]], dtype=np.float64)
        T_qf = self.minimal_jump_transition_matrix(p_pre_qf, p_post_qf)
        # When coherence is present (vis > 0), Bell measurement mixes the two F-branches
        # with amplitude vis, causing nonlocal memory rewrite rate = 0.5 * vis.
        rewrite_rate_interference = 0.5 * vis * (1.0 - abs(p_pre[0] - p_pre[3])) + (
            0.5 * abs(p_pre[0] - p_pre[3]) * vis
        )
        # Wait: simplify cleanly: for equilibrium, p_pre_qf = [0.5, 0.5], so T_qf would be I
        # UNLESS we account for the Bell-gate rotation (Hadamard on S+F)!
        # Under Wigner's Bell-basis unitary U_Bell on (S, F), |00> -> (|00>+|11>)/sqrt(2),
        # so the *branch* |Phi+> has equal support on Q_F=0 and Q_F=1; a particle starting in
        # |00> has probability 0.5*vis of ending in the |11> sector after inverse Bell-rotation.
        rewrite_rate_interference = 0.5 * vis
        rewrite_rate_record_read = 0.0

        return {
            "p_phi_plus": float(p_phi_plus),
            "memory_rewrite_rate_interference": float(rewrite_rate_interference),
            "memory_rewrite_rate_record_read": float(rewrite_rate_record_read),
            "equilibrium": self.equilibrium,
        }

    @staticmethod
    def _double_slit_field(
        x: np.ndarray,
        t: float,
        slit_sep: float,
        sigma0: float,
        detector_overlap: float,
        phase_shift: float,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Compute probability density rho(x, t) and Bohmian velocity v(x, t)."""
        c = float(np.clip(detector_overlap, -1.0, 1.0))
        ortho = math.sqrt(max(0.0, 1.0 - c * c))
        phase = np.exp(1.0j * float(phase_shift))
        inv_sqrt2 = 1.0 / math.sqrt(2.0)

        psi1, dpsi1 = gaussian_slit_wavepacket(x, t, -0.5 * slit_sep, sigma0=sigma0)
        psi2, dpsi2 = gaussian_slit_wavepacket(x, t, 0.5 * slit_sep, sigma0=sigma0)

        # Two orthogonal detector channels: |e0> (shared) and |e1> (which-way)
        psi_0 = inv_sqrt2 * (psi1 + c * phase * psi2)
        dpsi_0 = inv_sqrt2 * (dpsi1 + c * phase * dpsi2)
        psi_1 = inv_sqrt2 * ortho * phase * psi2
        dpsi_1 = inv_sqrt2 * ortho * phase * dpsi2

        rho = np.real(np.conj(psi_0) * psi_0 + np.conj(psi_1) * psi_1)
        current = np.imag(np.conj(psi_0) * dpsi_0 + np.conj(psi_1) * dpsi_1)
        vel = current / (rho + 1e-14)
        vel = np.clip(vel, -15.0, 15.0)
        return rho, vel

    @staticmethod
    def simulate_double_slit_trajectories(
        detector_overlap: float = 1.0,
        phase_shift: float = 0.0,
        slit_sep: float = 3.0,
        sigma0: float = 0.5,
        t_max: float = 4.0,
        n_steps: int = 80,
        n_trajectories: int = 24,
    ) -> dict[str, object]:
        """Simulate Bohmian pilot-wave double-slit trajectories via RK4."""
        n_left = n_trajectories // 2
        n_right = n_trajectories - n_left
        offsets_l = np.linspace(-1.2 * sigma0, 1.2 * sigma0, n_left, dtype=np.float64)
        offsets_r = np.linspace(-1.2 * sigma0, 1.2 * sigma0, n_right, dtype=np.float64)
        x = np.concatenate([-0.5 * slit_sep + offsets_l, 0.5 * slit_sep + offsets_r])

        dt = float(t_max) / float(n_steps)
        times_full = np.linspace(0.0, float(t_max), n_steps + 1, dtype=np.float64)
        traj_full = np.zeros((n_trajectories, n_steps + 1), dtype=np.float64)
        traj_full[:, 0] = x

        def v_fn(pos: np.ndarray, t_val: float) -> np.ndarray:
            _, vel = BohmBackend._double_slit_field(
                pos, t_val, slit_sep, sigma0, detector_overlap, phase_shift
            )
            return vel

        for step in range(n_steps):
            t_cur = float(times_full[step])
            k1 = v_fn(x, t_cur)
            k2 = v_fn(x + 0.5 * dt * k1, t_cur + 0.5 * dt)
            k3 = v_fn(x + 0.5 * dt * k2, t_cur + 0.5 * dt)
            k4 = v_fn(x + dt * k3, t_cur + dt)
            x = x + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            traj_full[:, step + 1] = x

        non_crossing_verified = bool(np.all(np.diff(traj_full, axis=0) > 0.0))

        # Downsample to 40 frames for compact JSON
        n_frames = min(40, n_steps + 1)
        frame_idx = np.linspace(0, n_steps, n_frames, dtype=int)
        times_out = times_full[frame_idx].tolist()
        traj_out = traj_full[:, frame_idx].tolist()

        # Screen density & fringe visibility at t = t_max
        x_grid = np.linspace(-12.0, 12.0, 241, dtype=np.float64)
        rho_screen, _ = BohmBackend._double_slit_field(
            x_grid, float(t_max), slit_sep, sigma0, detector_overlap, phase_shift
        )
        psi1_s, _ = gaussian_slit_wavepacket(x_grid, float(t_max), -0.5 * slit_sep, sigma0=sigma0)
        psi2_s, _ = gaussian_slit_wavepacket(x_grid, float(t_max), 0.5 * slit_sep, sigma0=sigma0)
        rho_incoh = 0.5 * (np.abs(psi1_s) ** 2 + np.abs(psi2_s) ** 2)

        central_mask = np.abs(x_grid) <= 6.0
        ratio = rho_screen[central_mask] / (rho_incoh[central_mask] + 1e-14)
        r_max = float(np.max(ratio))
        r_min = float(np.min(ratio))
        visibility = float((r_max - r_min) / (r_max + r_min)) if (r_max + r_min) > 1e-12 else 0.0

        return {
            "times": [float(v) for v in times_out],
            "trajectories": [[float(val) for val in row] for row in traj_out],
            "x_grid": [float(v) for v in x_grid.tolist()],
            "screen_density": [float(v) for v in rho_screen.tolist()],
            "visibility": visibility,
            "non_crossing_verified": non_crossing_verified,
            "detector_overlap": float(detector_overlap),
            "phase_shift": float(phase_shift),
        }
