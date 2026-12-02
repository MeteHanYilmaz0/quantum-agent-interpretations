"""Epistemic boundary separating ontic quantum state from agent observations.

Also provides an AST static auditor (`audit_no_cheating`) that enforces
zero hidden randomness or Born-sampling inside pure unitary modules.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

import torch
from torch import Tensor

from core.quantum_kernel import BranchNode, pauli_x, pauli_y, pauli_z

_FORBIDDEN_RANDOM_MODULES = {"random"}
_FORBIDDEN_RANDOM_CALLS = {
    "rand",
    "randn",
    "randint",
    "random",
    "uniform",
    "choice",
    "multinomial",
    "bernoulli",
    "default_rng",
    "normal",
}


@dataclass(frozen=True)
class EpistemicObservation:
    """Strictly classical local record exposed to an agent.

    Never contains complex amplitudes, statevectors, or branch norms.
    """

    memory_bits: tuple[int, ...]
    prep_knob: Optional[float] = None
    step: int = 0
    fragment_features: Optional[tuple[float, ...]] = None

    def __post_init__(self) -> None:
        for b in self.memory_bits:
            if b not in (0, 1):
                raise ValueError(f"memory_bits must be 0/1, got {b}")
        if self.prep_knob is not None:
            if isinstance(self.prep_knob, complex):
                raise TypeError("prep_knob must be real float, not complex")
            object.__setattr__(self, "prep_knob", float(self.prep_knob))
        if self.fragment_features is not None:
            cleaned = []
            for v in self.fragment_features:
                if isinstance(v, complex):
                    raise TypeError("fragment_features must be real floats")
                cleaned.append(float(v))
            object.__setattr__(self, "fragment_features", tuple(cleaned))


class EpistemicFilter:
    """Strips ontic wavefunctions and branch norms before agent perception."""

    @staticmethod
    def observe_branch(
        branch: BranchNode,
        prep_knob: Optional[float] = None,
        step: int = 0,
    ) -> EpistemicObservation:
        return EpistemicObservation(
            memory_bits=branch.memory_bits,
            prep_knob=prep_knob,
            step=step,
            fragment_features=None,
        )

    @staticmethod
    def observe_environment_fragment(
        rho_fragment: Tensor,
        step: int = 0,
    ) -> EpistemicObservation:
        """Convert a local reduced density matrix of an environment fragment
        into real classical expectation/density features (no system qubit S).
        """
        dim = rho_fragment.shape[0]
        if dim == 2:
            paulis = [pauli_x(), pauli_y(), pauli_z()]
            feats = [float(torch.trace(rho_fragment @ p).real.item()) for p in paulis]
        else:
            # Extract real and imaginary parts of upper triangle + diagonal
            feats = []
            for i in range(dim):
                feats.append(float(rho_fragment[i, i].real.item()))
                for j in range(i + 1, dim):
                    val = rho_fragment[i, j]
                    feats.append(float(val.real.item()))
                    feats.append(float(val.imag.item()))
        return EpistemicObservation(
            memory_bits=(),
            prep_knob=None,
            step=step,
            fragment_features=tuple(feats),
        )


def audit_no_cheating(file_paths: Iterable[str | Path]) -> dict:
    """AST-inspect Python files to verify zero random imports or sampling calls."""
    violations: list[str] = []
    checked: list[str] = []

    for fp in file_paths:
        path = Path(fp)
        checked.append(str(path))
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_mod = alias.name.split(".")[0]
                    if root_mod in _FORBIDDEN_RANDOM_MODULES:
                        violations.append(
                            f"{path.name}:{node.lineno}: forbidden import '{alias.name}'"
                        )
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                if mod in _FORBIDDEN_RANDOM_MODULES or (
                    mod in {"numpy", "torch"}
                    and any(a.name == "random" for a in node.names)
                ):
                    violations.append(
                        f"{path.name}:{node.lineno}: forbidden import from '{node.module}'"
                    )
            elif isinstance(node, ast.Attribute):
                if node.attr == "random" and isinstance(node.value, ast.Name):
                    if node.value.id in {"np", "numpy", "torch"}:
                        violations.append(
                            f"{path.name}:{node.lineno}: forbidden attribute '{node.value.id}.random'"
                        )
            elif isinstance(node, ast.Call):
                fn_name = None
                if isinstance(node.func, ast.Name):
                    fn_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    fn_name = node.func.attr
                if fn_name in _FORBIDDEN_RANDOM_CALLS:
                    violations.append(
                        f"{path.name}:{node.lineno}: forbidden random call '{fn_name}()'"
                    )

    return {
        "passed": len(violations) == 0,
        "checked_files": checked,
        "violations": violations,
    }
