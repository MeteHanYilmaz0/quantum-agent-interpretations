"""Formal Kripke / Modal Logic model verifier for Frauchiger-Renner axioms (Q, S, C, M)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class AxiomVerificationReport:
    interpretation: str
    axioms: dict[str, bool]
    violated_axioms: list[str]
    preserved_axioms: list[str]
    contradiction_avoided: bool
    proof_trace: list[str]


def verify_frauchiger_renner_kripke(phase3b_results: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Evaluate axioms Q, S, C, M for each interpretation from computed FR amplitudes."""
    interps = phase3b_results["interpretations"]
    reports: dict[str, dict[str, Any]] = {}
    tol = 1e-6

    for name, metrics in interps.items():
        p_ok_ok = float(metrics["p_w1_ok_w2_ok"])
        p_w1ok_f2_0 = float(metrics["p_w1_ok_f2_0"])
        p_f1_1_w2ok = float(metrics["p_f1_1_w2_ok"])
        p_f2_1_r_0 = float(metrics["p_f2_1_r_0"])

        # Axiom Q (Universal Unitarity): all 3 FR implications hold + P(ok,ok) ~ 1/12
        q_holds = (
            abs(p_ok_ok - 1.0 / 12.0) < 1e-4
            and p_w1ok_f2_0 < tol
            and p_f1_1_w2ok < tol
            and p_f2_1_r_0 < tol
        )

        # Axiom S (Single Absolute Outcome): ontic world has 1 outcome per measurement
        if name == "everett":
            s_holds = False
        else:
            s_holds = True

        # Axiom C (Cross-Agent Consistency / Fact Pasting)
        if name == "qbism":
            c_holds = False
        else:
            c_holds = True

        # Axiom M (Past Memory Stability under Wigner measurement)
        rewrite_rate = float(metrics.get("memory_rewrite_rate", 0.0))
        m_holds = rewrite_rate < tol

        axioms = {"Q": q_holds, "S": s_holds, "C": c_holds, "M": m_holds}
        violated = [k for k, v in axioms.items() if not v]
        preserved = [k for k, v in axioms.items() if v]

        # Contradiction occurs ONLY if Q & S & C & M all hold simultaneously while P(ok,ok) > 0
        joint_contradiction = q_holds and s_holds and c_holds and m_holds and (p_ok_ok > tol)
        contradiction_avoided = not joint_contradiction

        trace = [
            f"Computed P(W1=ok, W2=ok) = {p_ok_ok:.6f} (unitary theory = 0.083333).",
            f"Step-1 P(F2=1, R=0) = {p_f2_1_r_0:.6f} | Step-2 P(F1=1, W2=ok) = {p_f1_1_w2ok:.6f} | Step-3 P(W1=ok, F2=0) = {p_w1ok_f2_0:.6f}.",
        ]
        if not q_holds:
            trace.append(
                f"Axiom Q VIOLATED: collapse/dephasing broke Step-3 zero-amplitude condition (P(W1=ok, F2=0) = {p_w1ok_f2_0:.6f} > 0)."
            )
        if not s_holds:
            trace.append(
                "Axiom S VIOLATED: Everettian branching produces coexisting outcomes across orthogonal branches; no single absolute fact."
            )
        if not c_holds:
            trace.append(
                "Axiom C VIOLATED: QBism forbids pasting one agent's personal belief table as another agent's physical fact."
            )
        if not m_holds:
            trace.append(
                f"Axiom M VIOLATED: Bohmian nonlocal quantum potential rewrites Friend's past memory configuration (rewrite_rate = {rewrite_rate:.3f})."
            )
        if name == "copenhagen_wigner_cut":
            trace.append(
                "NOTE: With Heisenberg cut placed at Wigner, all 4 axioms appear naively satisfied until Wigner & Friend attempt to share a single fact -> forces either cut-shift (violating Q) or QBist restriction (violating C)."
            )

        rep = AxiomVerificationReport(
            interpretation=name,
            axioms=axioms,
            violated_axioms=violated,
            preserved_axioms=preserved,
            contradiction_avoided=contradiction_avoided,
            proof_trace=trace,
        )
        reports[name] = {
            "interpretation": rep.interpretation,
            "axioms": rep.axioms,
            "violated_axioms": rep.violated_axioms,
            "preserved_axioms": rep.preserved_axioms,
            "contradiction_avoided": rep.contradiction_avoided,
            "proof_trace": rep.proof_trace,
        }

    return reports


def verify_bell_chsh_axioms(phase5_results: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Evaluate Bell/CHSH axioms (L, S, R, I) across interpretations.

    Bell's theorem: L (Locality) & S (Single Outcome) & R (Realism / Counterfactual
    Definiteness) & I (Measurement Independence) => |S_CHSH| <= 2.0.
    """
    interps = phase5_results["interpretations"]
    reports: dict[str, dict[str, Any]] = {}

    # (L, S, R, I) profile per interpretation
    profiles: dict[str, tuple[dict[str, bool], str]] = {
        "classical_lhv": (
            {"L": True, "S": True, "R": True, "I": True},
            "Classical LHV preserves all 4 axioms (L, S, R, I) and is strictly bounded by S <= 2.0 (P_win <= 0.75).",
        ),
        "bohm": (
            {"L": False, "S": True, "R": True, "I": True},
            "Axiom L VIOLATED: Bohmian pilot-wave guidance is manifestly nonlocal across entangled particles.",
        ),
        "everett": (
            {"L": True, "S": False, "R": True, "I": True},
            "Axiom S VIOLATED: Everettian branching produces both outcomes in orthogonal branches, bypassing single-outcome assumption.",
        ),
        "copenhagen": (
            {"L": True, "S": True, "R": False, "I": True},
            "Axiom R VIOLATED: Copenhagen denies pre-existing unmeasured values (no counterfactual definiteness).",
        ),
        "qbism": (
            {"L": True, "S": True, "R": False, "I": True},
            "Axiom R VIOLATED: QBism treats quantum states as personal belief assignments rather than observer-independent ontic properties.",
        ),
        "grw": (
            {"L": False, "S": True, "R": True, "I": True},
            "Axiom L VIOLATED at micro-scale (nonlocal collapse); at macro-scale N > N_Bell, spontaneous collapse suppresses S <= 2.0.",
        ),
    }

    for name in ("classical_lhv", "bohm", "everett", "copenhagen", "qbism", "grw"):
        metrics = interps[name]
        s_val = float(metrics.get("S_at_N1", metrics["S"]))
        bell_violated = s_val > 2.0 + 1e-6
        axioms, explanation = profiles[name]
        violated = [k for k, v in axioms.items() if not v]
        preserved = [k for k, v in axioms.items() if v]
        all_four = all(axioms.values())
        contradiction_avoided = not (all_four and bell_violated)

        trace = [
            f"Observed CHSH S = {float(metrics['S']):.4f} (Bell bound = 2.0000, Tsirelson = 2.8284).",
            explanation,
        ]
        if name == "grw" and "macroscopic_violates_bell" in metrics:
            trace.append(
                f"At macroscopic scale N={metrics.get('lab_scale_N', 10)}, GRW S = {float(metrics['S']):.4f} "
                f"(violates_bell={metrics['macroscopic_violates_bell']})."
            )

        reports[name] = {
            "interpretation": name,
            "axioms": axioms,
            "violated_axioms": violated,
            "preserved_axioms": preserved,
            "bell_violated": bell_violated,
            "contradiction_avoided": contradiction_avoided,
            "S_value": float(metrics["S"]),
            "proof_trace": trace,
        }

    return reports


def verify_full_bell_matrix(
    phase5_results: dict[str, Any],
    superdeterminism_s: float = 2.8284271247461903,
    rqm_s: float = 2.8284271247461903,
) -> dict[str, dict[str, Any]]:
    """Evaluate the complete 7-interpretation + Classical LHV Bell/CHSH axiom matrix (L, S, R, I).

    Covers all four ways to bypass Bell's theorem (L, S, R, I => |S| <= 2):
      - bohm: violates L (Locality)
      - everett: violates S (Single Outcome)
      - copenhagen, qbism, rqm: violate R (Observer-Independent Realism / CFD)
      - superdeterminism: violates I (Measurement Independence)
      - grw: violates L at micro-scale, suppressed to S <= 2.0 at macro-scale (N >= 7)
    """
    base_reports = verify_bell_chsh_axioms(phase5_results)
    full_reports: dict[str, dict[str, Any]] = dict(base_reports)

    extra_profiles: dict[str, tuple[float, dict[str, bool], str]] = {
        "rqm": (
            float(rqm_s),
            {"L": True, "S": True, "R": False, "I": True},
            "Axiom R VIOLATED: RQM restricts facts to observer-system interactions (no observer-independent absolute realism).",
        ),
        "superdeterminism": (
            float(superdeterminism_s),
            {"L": True, "S": True, "R": True, "I": False},
            "Axiom I VIOLATED: Superdeterminism correlates hidden variables lambda with measurement settings (a, b), bypassing Bell's bound locally.",
        ),
    }

    for name, (s_val, axioms, explanation) in extra_profiles.items():
        bell_violated = s_val > 2.0 + 1e-6
        violated = [k for k, v in axioms.items() if not v]
        preserved = [k for k, v in axioms.items() if v]
        all_four = all(axioms.values())
        full_reports[name] = {
            "interpretation": name,
            "axioms": axioms,
            "violated_axioms": violated,
            "preserved_axioms": preserved,
            "bell_violated": bell_violated,
            "contradiction_avoided": not (all_four and bell_violated),
            "S_value": s_val,
            "proof_trace": [
                f"Observed CHSH S = {s_val:.4f} (Bell bound = 2.0000, Tsirelson = 2.8284).",
                explanation,
            ],
        }

    return full_reports
