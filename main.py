
"""Run the original-paper reconstruction and export presentation-ready outputs."""

from pathlib import Path
import json

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from data import SOURCE
from model import solve_model
from analysis import build_reports
from visualization import create_charts


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"


def format_excel(excel_path):
    """Format the Excel workbook for presentation."""

    wb = load_workbook(excel_path)

    # General formatting for all sheets
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        ws.row_dimensions[1].height = 30

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = Font(
                color="FFFFFF",
                bold=True,
                size=11
            )
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Set column widths automatically
        for column in ws.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            ws.column_dimensions[column_letter].width = min(
                max(max_length + 4, 14),
                35
            )

        # Center cell contents
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

    # Format Crop Results
    if "Crop Results" in wb.sheetnames:
        ws = wb["Crop Results"]

        for row in range(2, ws.max_row + 1):
            for col in range(2, ws.max_column + 1):
                ws.cell(row, col).number_format = "#,##0.00"

        # Percentage column
        for col in range(1, ws.max_column + 1):
            if ws.cell(1, col).value == "Area_share_percent":
                for row in range(2, ws.max_row + 1):
                    ws.cell(row, col).number_format = "0.00"

    # Format Constraints
    if "Constraints" in wb.sheetnames:
        ws = wb["Constraints"]

        # Add analytical columns
        ws.cell(1, 6, "Utilization (%)")
        ws.cell(1, 7, "Status")

        for row in range(2, ws.max_row + 1):
            constraint = str(ws.cell(row, 1).value)
            limit = float(ws.cell(row, 2).value)
            used = float(ws.cell(row, 3).value)
            slack = float(ws.cell(row, 4).value)

            # Calculate utilization
            if limit != 0:
                utilization = used / limit
            else:
                utilization = 0

            ws.cell(row, 6, utilization)
            ws.cell(row, 6).number_format = "0.00%"

            # Determine active/inactive status
            status = (
                "Active"
                if abs(slack) < 1e-6
                else "Inactive"
            )

            ws.cell(row, 7, status)

            if status == "Active":
                ws.cell(row, 7).fill = PatternFill(
                    fill_type="solid",
                    fgColor="FCE4D6"
                )
                ws.cell(row, 7).font = Font(
                    color="C00000",
                    bold=True
                )
            else:
                ws.cell(row, 7).fill = PatternFill(
                    fill_type="solid",
                    fgColor="E2F0D9"
                )
                ws.cell(row, 7).font = Font(
                    color="548235",
                    bold=True
                )

        # Format numeric columns
        for row in range(2, ws.max_row + 1):
            for col in (2, 3, 4):
                ws.cell(row, col).number_format = "#,##0.00"

        # Format new headers
        for cell in ws[1]:
            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="1F4E78"
            )
            cell.font = Font(
                color="FFFFFF",
                bold=True,
                size=11
            )
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Recalculate widths after adding columns
        for column in ws.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            ws.column_dimensions[column_letter].width = min(
                max(max_length + 4, 14),
                35
            )

        ws.auto_filter.ref = ws.dimensions
        ws.freeze_panes = "A2"

    # Format Summary numeric values
    if "Summary" in wb.sheetnames:
        ws = wb["Summary"]

        for row in range(2, ws.max_row + 1):
            ws.cell(row, 2).number_format = "#,##0.00"

    # Format Validation
    if "Validation" in wb.sheetnames:
        ws = wb["Validation"]

        for row in range(2, ws.max_row + 1):
            cell = ws.cell(row, 2)

            if cell.value == "PASS":
                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="E2F0D9"
                )
                cell.font = Font(
                    color="548235",
                    bold=True
                )
            else:
                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="FCE4D6"
                )
                cell.font = Font(
                    color="C00000",
                    bold=True
                )

    wb.save(excel_path)


def main():
    OUT.mkdir(exist_ok=True)
    CHARTS.mkdir(exist_ok=True)

    # Solve optimization model
    solution = solve_model()

    # Build result tables and validation checks
    crop_rows, constraint_rows, checks = build_reports(solution)

    # CSV outputs
    pd.DataFrame(crop_rows).to_csv(
        OUT / "crop_results.csv",
        index=False
    )

    pd.DataFrame(constraint_rows).to_csv(
        OUT / "constraint_analysis.csv",
        index=False
    )

    # Create Excel workbook
    excel_path = OUT / "report.xlsx"

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:

        pd.DataFrame(crop_rows).to_excel(
            writer,
            sheet_name="Crop Results",
            index=False
        )

        pd.DataFrame(constraint_rows).to_excel(
            writer,
            sheet_name="Constraints",
            index=False
        )

        pd.DataFrame([
            {
                "Metric": "Maximum total production (ton)",
                "Value": solution["objective_ton"]
            },
            {
                "Metric": "Total land used (km2)",
                "Value": solution["total_area_km2"]
            },
            {
                "Metric": "Solver status",
                "Value": solution["solver_result"].message
            }
        ]).to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        pd.DataFrame([
            {
                "Check": key,
                "Result": "PASS" if value else "FAIL"
            }
            for key, value in checks.items()
        ]).to_excel(
            writer,
            sheet_name="Validation",
            index=False
        )

    # Format Excel workbook
    format_excel(excel_path)

    # Plain-text summary
    lines = [
        "SICHUAN AGRICULTURE OPTIMIZATION",
        "=" * 36,
        f"Solver status: {solution['solver_result'].message}",
        f"Maximum total production (tons): {solution['objective_ton']:.6f}",
        f"Total sown area (km^2): {solution['total_area_km2']:.6f}",
        "",
        "Crop allocation and production:",
    ]

    for row in crop_rows:
        lines.append(
            f"{row['Crop']}: "
            f"area={row['Area_km2']:.6f} km^2; "
            f"production={row['Production_ton']:.6f} tons; "
            f"minimum demand={row['Minimum_demand_ton']:.6f} tons"
        )

    lines += ["", "Validation:"]

    lines += [
        f"{key}: {'PASS' if value else 'FAIL'}"
        for key, value in checks.items()
    ]

    lines += ["", "Source:", SOURCE]

    (OUT / "summary.txt").write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    # Machine-readable summary
    summary = {
        "objective_ton": solution["objective_ton"],
        "total_area_km2": solution["total_area_km2"],
        "checks": checks,
        "source": SOURCE,
    }

    (OUT / "summary.json").write_text(
        json.dumps(
            summary,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    # Create charts
    create_charts(
        solution,
        crop_rows,
        constraint_rows,
        CHARTS
    )

    # Print terminal output
    print("\n".join(lines))
    print(f"\nExcel report saved at: {excel_path}")
    print(f"Files saved in: {OUT}")


if __name__ == "__main__":
    main()
