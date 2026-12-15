# Sichuan Agriculture Optimization — Original Model Reconstruction

This project reconstructs the linear programming model in:

Kaiquan Fan (2025), *Agriculture Optimization Based on Linear Programming and Python Algorithm: Take Sichuan Province as an Example*, Proceedings of EMITI 2025, pp. 157–161. DOI: 10.5220/001432400004718.

## Scope and data integrity

- All input parameters are transcribed from the paper's Sections 2–3 and Tables 1–3.
- No synthetic crop data or invented historical observations are added.
- Percentages, slack values, total production, and charts are calculated from the source inputs and solver output.
- The paper's printed demand equation (7), `x_i >= d_i`, is dimensionally inconsistent because `x_i` is land area while `d_i` is production. The paper's Table 3 gives the production constraint `x_i * u_i >= d_i`; this reconstruction uses that form and documents the discrepancy.

## Model

Decision variables:
- `x_grains`, `x_tubers`, `x_beans`: sown area in km².

Objective:
- Maximize `314.5*x_grains + 418.7*x_tubers + 231.1*x_beans` (tons).

Constraints:
- Pesticide expenditure budget.
- Fertilizer expenditure budget.
- Total sown area no greater than 62,934 km².
- Production of each crop group at least its minimum demand.
- Nonnegative decision variables.

## Run

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Outputs

The program generates:
- `outputs/crop_results.csv`
- `outputs/constraint_analysis.csv`
- `outputs/report.xlsx`
- `outputs/summary.txt`
- `outputs/summary.json`
- `outputs/charts/land_allocation.png`
- `outputs/charts/production_vs_demand.png`
- `outputs/charts/constraint_utilization.png`

## Solver note

The paper says it uses `gurobipy`. This independent reconstruction uses `scipy.optimize.linprog` with the HiGHS backend. It solves the same stated LP; it does not claim to reproduce Gurobi's internal algorithm or implementation.
