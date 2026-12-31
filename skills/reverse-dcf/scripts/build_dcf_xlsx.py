#!/usr/bin/env python3
"""reverse-dcf: Build FCFF DCF + 5x5 WACC/Growth Sensitivity + Reverse DCF Excel workbook."""
import argparse, os
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
except ImportError:
    openpyxl = None

if openpyxl is not None:
    BLUE = Font(name="Calibri", size=10, color="0000FF")
    BLACK = Font(name="Calibri", size=10, color="000000")
    BOLD = Font(name="Calibri", size=10, bold=True, color="000000")
    HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    HDR_FILL = PatternFill("solid", fgColor="1F2937")
    TITLE = Font(name="Calibri", size=13, bold=True, color="1F2937")

def build(out_path):
    if openpyxl is None:
        raise SystemExit("openpyxl is required for Excel output: pip install openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DCF and Reverse DCF"
    ws["A1"] = "FCFF DCF & Reverse DCF Valuation Template (5-Year Forecast Cap)"
    ws["A1"].font = TITLE
    ws["A2"] = "Units: USD millions (except per-share price in USD and %) | Blue = Input, Black = Formula"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")

    inputs = [
        (4, "Base Year Revenue (FY0)", 15456.0, "#,##0.0"),
        (5, "5-Year Revenue CAGR Assumption", 0.08, "0.0%"),
        (6, "Normalized EBIT Margin", 0.22, "0.0%"),
        (7, "Cash Tax Rate", 0.21, "0.0%"),
        (8, "Reinvestment Rate (% of Revenue)", 0.025, "0.0%"),
        (9, "WACC (Discount Rate)", 0.09, "0.0%"),
        (10, "Terminal Growth Rate (g)", 0.03, "0.0%"),
        (11, "Net Debt (Debt - Cash)", -2880.0, "#,##0.0"),
        (12, "Diluted Shares (millions)", 444.0, "#,##0.0"),
        (13, "Current Share Price (USD)", 95.0, "$#,##0.00"),
    ]
    ws["A3"] = "Key Valuation Inputs"; ws["A3"].font = BOLD
    for r, lbl, val, fmt in inputs:
        ws.cell(r, 1, lbl).font = BLACK
        c = ws.cell(r, 2, val); c.font = BLUE; c.number_format = fmt

    # 5-Year FCFF Projection Table (rows 15-23)
    headers = ["FCFF Projection (USD M)", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]
    for i, h in enumerate(headers, 1):
        c = ws.cell(15, i, h); c.font = HDR_FONT; c.fill = HDR_FILL
        c.alignment = Alignment(horizontal="right" if i > 1 else "left")

    rows = [
        (16, "Projected Revenue", False),
        (17, "EBIT", False),
        (18, "NOPAT", False),
        (19, "Less: Net Reinvestment", False),
        (20, "Unlevered Free Cash Flow (FCFF)", True),
        (21, "Discount Factor", False),
        (22, "PV of FCFF", True),
    ]
    for r, lbl, b in rows:
        ws.cell(r, 1, lbl).font = BOLD if b else BLACK

    for yr in range(1, 6):
        col = openpyxl.utils.get_column_letter(1 + yr)
        pcol = openpyxl.utils.get_column_letter(yr)
        ws[f"{col}16"] = f"=$B$4*(1+$B$5)" if yr == 1 else f"={pcol}16*(1+$B$5)"
        ws[f"{col}17"] = f"={col}16*$B$6"
        ws[f"{col}18"] = f"={col}17*(1-$B$7)"
        ws[f"{col}19"] = f"={col}16*$B$8"
        ws[f"{col}20"] = f"={col}18-{col}19"
        ws[f"{col}21"] = f"=1/((1+$B$9)^{yr})"
        ws[f"{col}22"] = f"={col}20*{col}21"
        for r in (16, 17, 18, 19, 20, 22):
            ws[f"{col}{r}"].font = BOLD if r in (20, 22) else BLACK
            ws[f"{col}{r}"].number_format = "#,##0.0"
        ws[f"{col}21"].font = BLACK; ws[f"{col}21"].number_format = "0.000"

    # Valuation Bridge & Reverse DCF Check (rows 24-33)
    summary = [
        (24, "Sum of PV of 5-Year FCFF", "=SUM(B22:F22)", "#,##0.0"),
        (25, "Terminal Value (Gordon Growth)", "=F20*(1+$B$10)/($B$9-$B$10)", "#,##0.0"),
        (26, "PV of Terminal Value", "=B25*F21", "#,##0.0"),
        (27, "Implied Enterprise Value", "=B24+B26", "#,##0.0"),
        (28, "Implied Equity Value", "=B27-$B$11", "#,##0.0"),
        (29, "Implied Value per Share (USD)", "=B28/$B$12", "$#,##0.00"),
        (30, "Current Market Enterprise Value", "=($B$13*$B$12)+$B$11", "#,##0.0"),
        (31, "Reverse DCF: Market vs Model EV Gap (%)", "=IFERROR((B30-B27)/B27,0)", "0.0%"),
        (32, "Reverse DCF: Implied Year-5 FCFF Needed at Market EV", "=IFERROR((B30-B24)/F21*($B$9-$B$10)/(1+$B$10),0)", "#,##0.0"),
        (33, "Reverse DCF: Implied 5-Year FCFF CAGR to Match Market Price", "=IFERROR((B32/B20)^(1/4)-1,0)", "0.0%"),
    ]
    for r, lbl, f, fmt in summary:
        ws.cell(r, 1, lbl).font = BOLD if r in (27, 29, 33) else BLACK
        c = ws.cell(r, 2, f); c.font = BOLD if r in (27, 29, 33) else BLACK; c.number_format = fmt

    # 5x5 Sensitivity Table: Implied Value per Share (WACC rows vs Terminal g cols)
    ws["A35"] = "Sensitivity: Implied Value per Share (WACC vs Terminal Growth g)"; ws["A35"].font = BOLD
    g_vals = [0.02, 0.025, 0.03, 0.035, 0.04]
    w_vals = [0.075, 0.0825, 0.09, 0.0975, 0.105]
    ws.cell(36, 1, "WACC / Terminal g").font = HDR_FONT; ws.cell(36, 1).fill = HDR_FILL
    for j, g in enumerate(g_vals, 2):
        c = ws.cell(36, j, g); c.font = BLUE; c.number_format = "0.0%"
    for i, w in enumerate(w_vals, 37):
        wc = ws.cell(i, 1, w); wc.font = BLUE; wc.number_format = "0.00%"
        for j in range(2, 7):
            gcol = openpyxl.utils.get_column_letter(j)
            # Closed-form dynamic PV using projected FCFF B20:F20 at row WACC & col g
            expr = f"=((($B$20/(1+$A{i})^1+$C$20/(1+$A{i})^2+$D$20/(1+$A{i})^3+$E$20/(1+$A{i})^4+$F$20/(1+$A{i})^5)+($F$20*(1+{gcol}$36)/($A{i}-{gcol}$36))/(1+$A{i})^5)-$B$11)/$B$12"
            c = ws.cell(i, j, expr); c.font = BLACK; c.number_format = "$#,##0.00"

    ws.column_dimensions["A"].width = 52
    for c in ("B", "C", "D", "E", "F"):
        ws.column_dimensions[c].width = 14
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wb.save(out_path)
    print(f"Wrote {out_path} (FCFF DCF + Reverse DCF + 5x5 WACC/g sensitivity, 100% dynamic formulas).")

def main():
    p = argparse.ArgumentParser(description="Build DCF and Reverse DCF Excel workbook (dcf-and-reverse-dcf.xlsx)")
    p.add_argument("--out", default="dcf-and-reverse-dcf.xlsx", help="Output .xlsx path")
    args = p.parse_args()
    build(args.out)

if __name__ == "__main__":
    main()
