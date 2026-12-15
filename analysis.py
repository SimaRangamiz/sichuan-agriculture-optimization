"""Post-solution checks and constraint/slack analysis."""
import numpy as np
from data import (
    CROPS, YIELD_TON_PER_KM2, DEMAND_TON,
    TOTAL_SOWN_AREA_KM2,
    PESTICIDE_BUDGET_YUAN, FERTILIZER_BUDGET_YUAN,
)

def build_reports(solution):
    areas = solution["areas_km2"]
    production = solution["production_ton"]
    yields_ = np.asarray(YIELD_TON_PER_KM2, dtype=float)
    demand = np.asarray(DEMAND_TON, dtype=float)

    pesticide_used = solution["pesticide_cost_yuan"]
    fertilizer_used = solution["fertilizer_cost_yuan"]

    constraints = [
        {
            "Constraint": "Pesticide budget",
            "Limit": PESTICIDE_BUDGET_YUAN,
            "Used": pesticide_used,
            "Slack": PESTICIDE_BUDGET_YUAN - pesticide_used,
            "Unit": "yuan",
        },
        {
            "Constraint": "Fertilizer budget",
            "Limit": FERTILIZER_BUDGET_YUAN,
            "Used": fertilizer_used,
            "Slack": FERTILIZER_BUDGET_YUAN - fertilizer_used,
            "Unit": "yuan",
        },
        {
            "Constraint": "Total sown area",
            "Limit": TOTAL_SOWN_AREA_KM2,
            "Used": solution["total_area_km2"],
            "Slack": TOTAL_SOWN_AREA_KM2 - solution["total_area_km2"],
            "Unit": "km^2",
        },
    ]

    crop_rows = []
    for i, crop in enumerate(CROPS):
        crop_rows.append({
            "Crop": crop,
            "Area_km2": float(areas[i]),
            "Area_share_percent": float(100 * areas[i] / areas.sum()),
            "Yield_ton_per_km2": float(yields_[i]),
            "Production_ton": float(production[i]),
            "Minimum_demand_ton": float(demand[i]),
            "Demand_surplus_ton": float(production[i] - demand[i]),
        })
        constraints.append({
            "Constraint": f"Minimum demand - {crop}",
            "Limit": float(demand[i]),
            "Used": float(production[i]),
            "Slack": float(production[i] - demand[i]),
            "Unit": "ton",
        })

    # Numerical feasibility checks with a small tolerance.
    checks = {
        "Solver optimal": solution["solver_result"].success,
        "Nonnegative areas": bool(np.all(areas >= -1e-7)),
        "Land constraint": bool(solution["total_area_km2"] <= TOTAL_SOWN_AREA_KM2 + 1e-5),
        "Pesticide budget": bool(pesticide_used <= PESTICIDE_BUDGET_YUAN + 1e-4),
        "Fertilizer budget": bool(fertilizer_used <= FERTILIZER_BUDGET_YUAN + 1e-4),
        "Demand constraints": bool(np.all(production >= demand - 1e-5)),
    }
    return crop_rows, constraints, checks
