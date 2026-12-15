"""Charts generated only from the model's computed solution."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from data import CROPS, DEMAND_TON, TOTAL_SOWN_AREA_KM2

def create_charts(solution, crop_rows, constraints, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    areas = solution["areas_km2"]
    production = solution["production_ton"]
    demand = np.asarray(DEMAND_TON, dtype=float)

    # Land allocation
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(CROPS, areas)
    ax.set_title("Optimal land allocation")
    ax.set_ylabel("Area (km²)")
    ax.set_xlabel("Crop group")
    fig.tight_layout()
    fig.savefig(output_dir / "land_allocation.png", dpi=180)
    plt.close(fig)

    # Production versus minimum demand
    x = np.arange(len(CROPS))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(x - width/2, production, width, label="Model production")
    ax.bar(x + width/2, demand, width, label="Minimum demand")
    ax.set_xticks(x, CROPS)
    ax.set_ylabel("Production (tons)")
    ax.set_title("Production and minimum demand")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "production_vs_demand.png", dpi=180)
    plt.close(fig)

    # Resource usage ratios (computed from paper inputs and solution)
    resource_names = ["Pesticide budget", "Fertilizer budget", "Sown area"]
    used = [
        solution["pesticide_cost_yuan"] / solution["pesticide_budget_yuan"] * 100,
        solution["fertilizer_cost_yuan"] / solution["fertilizer_budget_yuan"] * 100,
        solution["total_area_km2"] / TOTAL_SOWN_AREA_KM2 * 100,
    ]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(resource_names, used)
    ax.set_ylabel("Capacity used (%)")
    ax.set_title("Utilization of model constraints")
    ax.tick_params(axis="x", rotation=12)
    fig.tight_layout()
    fig.savefig(output_dir / "constraint_utilization.png", dpi=180)
    plt.close(fig)
