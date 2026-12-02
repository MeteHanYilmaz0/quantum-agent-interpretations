"""Phase 0 tests: tensor kernel invariants, AST zero-random audit, epistemic wall."""

import math
from pathlib import Path

import pytest
import torch

from core.epistemic_boundary import (
    EpistemicFilter,
    EpistemicObservation,
    audit_no_cheating,
)
from core.quantum_kernel import (
    active_branches,
    apply_cnot,
    apply_single_qubit_gate,
    basis_state,
    density_matrix,
    hadamard,
    mutual_information,
    partial_trace,
    ry,
    von_neumann_entropy,
)


def test_ast_zero_circularity_audit():
    root = Path(__file__).resolve().parent.parent
    res = audit_no_cheating(
        [
            root / "core" / "quantum_kernel.py",
            root / "backends" / "everett.py",
        ]
    )
    assert res["passed"], f"Forbidden random usage found: {res['violations']}"


def test_bell_state_unitarity_and_entropy():
    psi = basis_state((0, 0))
    psi = apply_single_qubit_gate(psi, hadamard(), target=0, n_qubits=2)
    psi = apply_cnot(psi, control=0, target=1, n_qubits=2)
    assert abs(float(torch.linalg.norm(psi).item()) - 1.0) < 1e-12

    rho = density_matrix(psi)
    rho_0 = partial_trace(rho, keep_qubits=[0], n_qubits=2)
    s0 = float(von_neumann_entropy(rho_0).item())
    assert abs(s0 - 1.0) < 1e-10

    mi = float(mutual_information(rho, [0], [1], n_qubits=2).item())
    assert abs(mi - 2.0) < 1e-10


def test_epistemic_filter_strips_ontic_amplitudes():
    psi = basis_state((0, 0))
    psi = apply_single_qubit_gate(psi, ry(0.8), target=0, n_qubits=2)
    psi = apply_cnot(psi, control=0, target=1, n_qubits=2)
    branches = active_branches(psi, agent_qubits=[1], n_qubits=2)
    assert len(branches) == 2

    obs = EpistemicFilter.observe_branch(branches[0], prep_knob=0.8)
    assert isinstance(obs, EpistemicObservation)
    assert obs.memory_bits == (0,)
    assert obs.prep_knob == 0.8
    assert not hasattr(obs, "branch_norm")
    assert not hasattr(obs, "unnormalized_rest_state")

    with pytest.raises(TypeError):
        EpistemicObservation(memory_bits=(0,), prep_knob=1.0 + 2.0j)  # type: ignore[arg-type]
