"""Deterministic symbolic regression for discovering closed-form betting laws."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import minimize_scalar
import sympy as sp


@dataclass
class SymbolicDiscovery:
    formula_str: str
    sympy_expr: str
    mse: float
    r2: float
    complexity: int
    pareto_front: list[dict[str, Any]]


def _ast_complexity(expr: sp.Expr) -> int:
    n_floats = len(expr.atoms(sp.Float))
    return int(sp.count_ops(expr)) + 1 + 2 * n_floats


def _r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    if ss_tot < 1e-12:
        return 1.0 if ss_res < 1e-8 else 0.0
    return float(1.0 - ss_res / ss_tot)


def _snap_number(val: float, tol: float = 0.03) -> sp.Expr:
    for target in (0.0, 0.5, 1.0, 1.5, 2.0, -0.5, -1.0):
        if abs(val - target) < tol:
            return sp.nsimplify(target, rational=True)
    return sp.Float(round(val, 4))


def discover_betting_law(
    thetas: np.ndarray,
    bets: np.ndarray,
    parsimony_penalty: float = 0.002,
) -> SymbolicDiscovery:
    """Fit a library of candidate symbolic laws in theta and select via Pareto + BIC."""
    th = np.asarray(thetas, dtype=np.float64)
    y = np.asarray(bets, dtype=np.float64)
    theta_sym = sp.Symbol("theta", real=True)

    candidates: list[tuple[str, sp.Expr, np.ndarray]] = []

    # 1. Constant: c0
    c0 = float(np.mean(y))
    c0_sym = _snap_number(c0)
    pred_const = np.full_like(y, float(c0_sym) if abs(c0 - float(c0_sym)) < 0.03 else c0)
    candidates.append(("constant", c0_sym, pred_const))

    # 2. Linear: c0 + c1 * theta
    A_lin = np.column_stack([np.ones_like(th), th])
    w_lin, *_ = np.linalg.lstsq(A_lin, y, rcond=None)
    pred_lin = A_lin @ w_lin
    expr_lin = _snap_number(w_lin[0]) + _snap_number(w_lin[1]) * theta_sym
    candidates.append(("linear", sp.simplify(expr_lin), pred_lin))

    # 3. Exact Born rule: cos(theta/2)**2
    pred_born = np.cos(th / 2.0) ** 2
    expr_born = sp.cos(theta_sym / 2) ** 2
    candidates.append(("born_cos2", expr_born, pred_born))

    # 4. Anti-Born: sin(theta/2)**2
    pred_anti = np.sin(th / 2.0) ** 2
    expr_anti = sp.sin(theta_sym / 2) ** 2
    candidates.append(("anti_born_sin2", expr_anti, pred_anti))

    # 5. Affine cosine: c0 + c1 * cos(theta)
    A_cos = np.column_stack([np.ones_like(th), np.cos(th)])
    w_cos, *_ = np.linalg.lstsq(A_cos, y, rcond=None)
    pred_cos = A_cos @ w_cos
    expr_cos = sp.simplify(_snap_number(w_cos[0]) + _snap_number(w_cos[1]) * sp.cos(theta_sym))
    candidates.append(("affine_cos", expr_cos, pred_cos))

    # 6. Power-law normalized Born: cos(theta/2)**p / (cos(theta/2)**p + sin(theta/2)**p)
    def _loss_ratio(p: float) -> float:
        c = np.clip(np.cos(th / 2.0), 1e-8, 1.0) ** p
        s = np.clip(np.sin(th / 2.0), 1e-8, 1.0) ** p
        return float(np.mean((c / (c + s) - y) ** 2))

    res_ratio = minimize_scalar(_loss_ratio, bounds=(0.2, 6.0), method="bounded")
    p_opt = float(res_ratio.x)
    c_p = np.clip(np.cos(th / 2.0), 1e-8, 1.0) ** p_opt
    s_p = np.clip(np.sin(th / 2.0), 1e-8, 1.0) ** p_opt
    pred_ratio = c_p / (c_p + s_p)
    p_sym = _snap_number(p_opt, tol=0.08)
    expr_ratio = sp.cos(theta_sym / 2) ** p_sym / (
        sp.cos(theta_sym / 2) ** p_sym + sp.sin(theta_sym / 2) ** p_sym
    )
    candidates.append(("power_ratio", expr_ratio, pred_ratio))

    # 7. Symmetry-ablated power law: 1 - sin(theta/2)**(2*p)
    def _loss_asym(p: float) -> float:
        pred = 1.0 - np.clip(np.sin(th / 2.0), 0.0, 1.0) ** (2.0 * p)
        return float(np.mean((pred - y) ** 2))

    res_asym = minimize_scalar(_loss_asym, bounds=(0.2, 5.0), method="bounded")
    p_asym = float(res_asym.x)
    pred_asym = 1.0 - np.clip(np.sin(th / 2.0), 0.0, 1.0) ** (2.0 * p_asym)
    p_asym_sym = _snap_number(2.0 * p_asym, tol=0.08)
    expr_asym = 1 - sp.sin(theta_sym / 2) ** p_asym_sym
    candidates.append(("asym_power", expr_asym, pred_asym))

    evaluated = []
    for name, expr, pred in candidates:
        mse = float(np.mean((pred - y) ** 2))
        r2 = _r2_score(y, pred)
        comp = _ast_complexity(expr)
        score = mse + parsimony_penalty * comp
        evaluated.append(
            {
                "name": name,
                "expr": expr,
                "sympy_str": str(expr),
                "mse": mse,
                "r2": r2,
                "complexity": comp,
                "score": score,
            }
        )

    # Build Pareto front (non-dominated in (complexity, mse))
    pareto = []
    for item in sorted(evaluated, key=lambda d: (d["complexity"], d["mse"])):
        if not any(
            p["complexity"] <= item["complexity"] and p["mse"] <= item["mse"] - 1e-9
            for p in pareto
        ):
            pareto.append(
                {
                    "name": item["name"],
                    "formula": item["sympy_str"],
                    "complexity": item["complexity"],
                    "mse": item["mse"],
                    "r2": item["r2"],
                }
            )

    best = min(evaluated, key=lambda d: d["score"])
    return SymbolicDiscovery(
        formula_str=best["sympy_str"],
        sympy_expr=best["sympy_str"],
        mse=best["mse"],
        r2=best["r2"],
        complexity=best["complexity"],
        pareto_front=pareto,
    )
