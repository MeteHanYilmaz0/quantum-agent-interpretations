"""Phase 2: Quantum Darwinism & Pointer State Discovery via Information Bottleneck."""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
import torch
from torch import Tensor, nn

from core.epistemic_boundary import EpistemicFilter
from core.quantum_kernel import (
    DTYPE,
    apply_two_qubit_gate,
    basis_state,
    bloch_operator,
    bloch_vector,
    density_matrix,
    partial_trace,
)
from explain.spectral_alignment import (
    compute_darwinism_curve,
    extract_learned_pointer_axis,
)


def _fibonacci_sphere_states(n_states: int) -> tuple[Tensor, np.ndarray]:
    """Generate `n_states` pure qubit states uniformly covering the Bloch sphere."""
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    states = []
    bloch_vecs = []
    for i in range(n_states):
        z = 1.0 - (2.0 * (i + 0.5)) / n_states
        radius = math.sqrt(max(0.0, 1.0 - z * z))
        phi = golden_angle * i
        x = math.cos(phi) * radius
        y = math.sin(phi) * radius
        theta = math.acos(max(-1.0, min(1.0, z)))
        c = math.cos(theta / 2.0)
        s = math.sin(theta / 2.0)
        ket = torch.tensor([c + 0.0j, s * (math.cos(phi) + 1.0j * math.sin(phi))], dtype=DTYPE)
        states.append(ket)
        bloch_vecs.append([x, y, z])
    return torch.stack(states, dim=0), np.asarray(bloch_vecs, dtype=np.float64)


class InformationBottleneckWorldModel(nn.Module):
    """1D latent bottleneck predicting disjoint env fragment F2 from F1."""

    def __init__(self, feat_dim: int) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(feat_dim, 32),
            nn.SiLU(),
            nn.Linear(32, 32),
            nn.SiLU(),
        )
        self.fc_mu = nn.Linear(32, 1)
        self.fc_logvar = nn.Linear(32, 1)
        self.decoder = nn.Sequential(
            nn.Linear(1, 32),
            nn.SiLU(),
            nn.Linear(32, 32),
            nn.SiLU(),
            nn.Linear(32, feat_dim),
        )

    def forward(self, x: Tensor, deterministic: bool = False) -> tuple[Tensor, Tensor, Tensor]:
        h = self.encoder(x)
        mu = self.fc_mu(h)
        logvar = torch.clamp(self.fc_logvar(h), min=-8.0, max=4.0)
        if deterministic:
            z = mu
        else:
            std = torch.exp(0.5 * logvar)
            eps = torch.randn_like(std)
            z = mu + std * eps
        recon = self.decoder(z)
        return recon, mu, logvar


def run_phase2_experiment(
    n_true: Sequence[float] = (1.0, 1.0, 1.0),
    g: float = math.pi / 4.0,
    k_env: int = 6,
    n_states: int = 128,
    n_steps: int = 260,
    beta_kl: float = 5e-4,
    seed: int = 42,
) -> dict[str, Any]:
    """Run Quantum Darwinism + IB world model for a fixed (n_true, g)."""
    torch.manual_seed(seed)
    np_n = np.asarray(n_true, dtype=np.float64)
    np_n = np_n / np.linalg.norm(np_n)

    n_qubits = 1 + k_env
    s_kets, bloch_vecs = _fibonacci_sphere_states(n_states)

    # Embed |psi_S> x |0...0>_E in batched (N, 2**n_qubits) tensor
    env_zero = basis_state((0,) * k_env)  # (2**k_env,)
    psi_batch = torch.einsum("ni,j->nij", s_kets, env_zero).reshape(n_states, 1 << n_qubits)

    op_n = bloch_operator(np_n)
    pauli_x = torch.tensor([[0.0, 1.0], [1.0, 0.0]], dtype=DTYPE)
    interaction = torch.kron(op_n, pauli_x)
    u_step = math.cos(g) * torch.eye(4, dtype=DTYPE) - 1.0j * math.sin(g) * interaction

    for k in range(1, k_env + 1):
        psi_batch = apply_two_qubit_gate(psi_batch, u_step, q1=0, q2=k, n_qubits=n_qubits)

    # Extract disjoint fragment observations via EpistemicFilter (agent never sees S)
    filt = EpistemicFilter()
    f1_feats = []
    f2_feats = []
    for i in range(n_states):
        rho_i = density_matrix(psi_batch[i])
        rho_f1 = partial_trace(rho_i, keep_qubits=[1, 2], n_qubits=n_qubits)
        rho_f2 = partial_trace(rho_i, keep_qubits=[3, 4], n_qubits=n_qubits)
        obs1 = filt.observe_environment_fragment(rho_f1, step=i)
        obs2 = filt.observe_environment_fragment(rho_f2, step=i)
        f1_feats.append(obs1.fragment_features)
        f2_feats.append(obs2.fragment_features)

    x_tensor = torch.tensor(f1_feats, dtype=torch.float32)
    y_tensor = torch.tensor(f2_feats, dtype=torch.float32)

    model = InformationBottleneckWorldModel(feat_dim=x_tensor.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=8e-3)

    final_mse = 0.0
    for _ in range(n_steps):
        opt.zero_grad()
        pred, mu, logvar = model(x_tensor, deterministic=False)
        mse = torch.mean((pred - y_tensor) ** 2)
        kl = -0.5 * torch.mean(1.0 + logvar - mu.pow(2) - logvar.exp())
        loss = mse + beta_kl * kl
        loss.backward()
        opt.step()
        final_mse = float(mse.item())

    with torch.no_grad():
        _, mu_eval, _ = model(x_tensor, deterministic=True)
        latent_z = mu_eval.squeeze(-1).cpu().numpy()

    alignment_stats = extract_learned_pointer_axis(bloch_vecs, latent_z, np_n)
    darwinism_curve = compute_darwinism_curve(np_n, g=g, k_env=k_env)

    return {
        "n_true": np_n.tolist(),
        "g": float(g),
        "k_env": k_env,
        "final_prediction_mse": final_mse,
        **alignment_stats,
        "darwinism_curve": darwinism_curve,
    }


def run_phase2_suite(seed: int = 42) -> dict[str, Any]:
    """Run coupling sweep g in [0, pi/4] + unknown axis rotation verification."""
    g_values = [0.0, 0.05, 0.15, 0.30, 0.50, math.pi / 4.0]
    default_axis = (1.0, 1.0, 1.0)
    sweep = [
        run_phase2_experiment(n_true=default_axis, g=g_val, seed=seed)
        for g_val in g_values
    ]
    rotated_axis = (2.0, -1.0, 0.3)
    axis_rotation_check = run_phase2_experiment(
        n_true=rotated_axis, g=math.pi / 4.0, seed=seed + 1
    )
    return {
        "coupling_sweep": sweep,
        "axis_rotation_check": axis_rotation_check,
    }
