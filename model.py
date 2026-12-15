"""Linear programming formulation of the original Sichuan paper."""
import numpy as np
from scipy.optimize import linprog

from data import (
    CROPS, YIELD_TON_PER_KM2, DEMAND_TON,
    PESTICIDE_COST_YUAN_PER_TON, PESTICIDE_USAGE_TON_PER_KM2,
    PESTICIDE_BUDGET_YUAN,
    FERTILIZER_COST_YUAN_PER_TON, FERTILIZER_USAGE_TON_PER_KM2,
    FERTILIZER_BUDGET_YUAN, TOTAL_SOWN_AREA_KM2,
)

def solve_model():
    yields_ = np.asarray(YIELD_TON_PER_KM2, dtype=float)
    demand = np.asarray(DEMAND_TON, dtype=float)

    # linprog minimizes. Negating the yield coefficients converts
    # the paper's maximization objective into an equivalent minimization.
    c = -yields_

    pesticide_cost_per_km2 = (
        PESTICIDE_COST_YUAN_PER_TON * PESTICIDE_USAGE_TON_PER_KM2
    )
    fertilizer_cost_per_km2 = (
        FERTILIZER_COST_YUAN_PER_TON * FERTILIZER_USAGE_TON_PER_KM2
    )

    # A_ub @ x <= b_ub
    # Demand constraints are multiplied by -1 to express >= as <=.
    A_ub = np.array([
        [pesticide_cost_per_km2] * len(CROPS),
        [fertilizer_cost_per_km2] * len(CROPS),
        [1.0] * len(CROPS),
        [-yields_[0], 0.0, 0.0],
        [0.0, -yields_[1], 0.0],
        [0.0, 0.0, -yields_[2]],
    ], dtype=float)

    b_ub = np.array([
        PESTICIDE_BUDGET_YUAN,
        FERTILIZER_BUDGET_YUAN,
        TOTAL_SOWN_AREA_KM2,
        -demand[0], -demand[1], -demand[2],
    ], dtype=float)

    result = linprog(
        c=c,
        A_ub=A_ub,
        b_ub=b_ub,
        bounds=[(0, None)] * len(CROPS),
        method="highs",
    )

    if not result.success:
        raise RuntimeError(f"Optimization failed: {result.message}")

    areas = result.x
    production = areas * yields_
    return {
        "solver_result": result,
        "areas_km2": areas,
        "production_ton": production,
        "objective_ton": float(production.sum()),
        "pesticide_cost_yuan": float(
            pesticide_cost_per_km2 * areas.sum()
        ),
        "fertilizer_cost_yuan": float(
            fertilizer_cost_per_km2 * areas.sum()
        ),
        "total_area_km2": float(areas.sum()),
        "pesticide_budget_yuan": float(PESTICIDE_BUDGET_YUAN),
        "fertilizer_budget_yuan": float(FERTILIZER_BUDGET_YUAN),
    }
