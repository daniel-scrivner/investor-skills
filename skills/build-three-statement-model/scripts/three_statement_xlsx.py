#!/usr/bin/env python3
"""build-three-statement-model: Generate a linked 3-statement Excel model (3 hist + 5 forecast years, 0.00 balance check)."""
import argparse, os
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    openpyxl = None

if openpyxl is not None:
    BLUE = Font(name="Calibri", size=10, color="0000FF")
    BLACK = Font(name="Calibri", size=10, color="000000")
    GREEN = Font(name="Calibri", size=10, color="008000")
    BOLD = Font(name="Calibri", size=10, bold=True, color="000000")
    HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    TITLE_FONT = Font(name="Calibri", size=13, bold=True, color="1F2937")
    HDR_FILL = PatternFill("solid", fgColor="1F2937")
    SUB_FILL = PatternFill("solid", fgColor="F3F4F6")
    BORDER = Border(bottom=Side(border_style="thin", color="D1D5DB"))

PERIODS = ["FY2024A", "FY2025A", "FY2026A", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"]

def header(ws, title, cols):
    ws["A1"] = title
    ws["A1"].font = TITLE_FONT
    ws["A2"] = "Units: USD millions | Blue = Input, Black = Formula, Green = Cross-Sheet Link | Forecast capped at 5 years"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")
    for idx, h in enumerate(cols, 1):
        c = ws.cell(4, idx, h)
        c.font = HDR_FONT
        c.fill = HDR_FILL
        c.alignment = Alignment(horizontal="right" if idx > 1 else "left")
    ws.column_dimensions["A"].width = 30
    for i in range(2, len(cols) + 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = 13
    ws.freeze_panes = "B5"

def build(out_path):
    if openpyxl is None:
        raise SystemExit("openpyxl is required for Excel output: pip install openpyxl")
    wb = openpyxl.Workbook()
    ws_a = wb.active
    ws_a.title = "Assumptions"
    header(ws_a, "Three-Statement Model — Forecast Drivers & Assumptions", ["Driver"] + PERIODS)

    drivers = [
        ("Revenue Growth (%)", [None, None, None, 0.08, 0.075, 0.07, 0.065, 0.06], "0.0%"),
        ("COGS (% of Revenue)", [None, None, None, 0.56, 0.555, 0.55, 0.545, 0.54], "0.0%"),
        ("OpEx (% of Revenue)", [None, None, None, 0.22, 0.218, 0.215, 0.212, 0.21], "0.0%"),
        ("D&A (% of Revenue)", [None, None, None, 0.04, 0.04, 0.04, 0.04, 0.04], "0.0%"),
        ("CapEx (% of Revenue)", [None, None, None, 0.05, 0.05, 0.048, 0.046, 0.045], "0.0%"),
        ("Tax Rate (%)", [None, None, None, 0.21, 0.21, 0.21, 0.21, 0.21], "0.0%"),
        ("Dividend Payout (% of NI)", [None, None, None, 0.25, 0.25, 0.25, 0.25, 0.25], "0.0%"),
    ]
    for r_off, (lbl, vals, fmt) in enumerate(drivers, 5):
        ws_a.cell(r_off, 1, lbl).font = BLACK
        for i, v in enumerate(vals):
            if v is not None:
                cell = ws_a.cell(r_off, 2 + i, v)
                cell.font = BLUE
                cell.number_format = fmt

    # Income Statement
    ws_is = wb.create_sheet("Income Statement")
    header(ws_is, "Income Statement (3 Historical + 5 Forecast Years)", ["Line Item"] + PERIODS)
    hist_rev = [12544.0, 13924.0, 15456.0]
    hist_cogs = [7150.0, 7867.0, 8655.0]
    hist_opex = [2885.0, 3133.0, 3400.0]
    hist_da = [500.0, 555.0, 618.0]
    hist_int = [80.0, 76.0, 72.0]
    hist_tax = [405.0, 482.0, 569.0]

    labels_is = [
        (5, "Revenue", True), (6, "Cost of Revenue", False), (7, "Gross Profit", True),
        (8, "Operating Expenses", False), (9, "D&A", False), (10, "Operating Income (EBIT)", True),
        (11, "Interest Expense", False), (12, "Pre-Tax Income (EBT)", True),
        (13, "Income Tax Expense", False), (14, "Net Income", True),
    ]
    for r, lbl, bld in labels_is:
        ws_is.cell(r, 1, lbl).font = BOLD if bld else BLACK

    for i in range(len(PERIODS)):
        col = openpyxl.utils.get_column_letter(2 + i)
        pcol = openpyxl.utils.get_column_letter(1 + i)
        if i < 3:
            ws_is[f"{col}5"] = hist_rev[i]; ws_is[f"{col}5"].font = BLUE
            ws_is[f"{col}6"] = hist_cogs[i]; ws_is[f"{col}6"].font = BLUE
            ws_is[f"{col}8"] = hist_opex[i]; ws_is[f"{col}8"].font = BLUE
            ws_is[f"{col}9"] = hist_da[i]; ws_is[f"{col}9"].font = BLUE
            ws_is[f"{col}11"] = hist_int[i]; ws_is[f"{col}11"].font = BLUE
            ws_is[f"{col}13"] = hist_tax[i]; ws_is[f"{col}13"].font = BLUE
        else:
            ws_is[f"{col}5"] = f"={pcol}5*(1+Assumptions!{col}5)"; ws_is[f"{col}5"].font = GREEN
            ws_is[f"{col}6"] = f"={col}5*Assumptions!{col}6"; ws_is[f"{col}6"].font = GREEN
            ws_is[f"{col}8"] = f"={col}5*Assumptions!{col}7"; ws_is[f"{col}8"].font = GREEN
            ws_is[f"{col}9"] = f"={col}5*Assumptions!{col}8"; ws_is[f"{col}9"].font = GREEN
            ws_is[f"{col}11"] = f"='Balance Sheet'!{pcol}11*0.04"; ws_is[f"{col}11"].font = GREEN
            ws_is[f"{col}13"] = f"=MAX(0,{col}12*Assumptions!{col}10)"; ws_is[f"{col}13"].font = GREEN

        ws_is[f"{col}7"] = f"={col}5-{col}6"; ws_is[f"{col}7"].font = BOLD
        ws_is[f"{col}10"] = f"={col}7-{col}8-{col}9"; ws_is[f"{col}10"].font = BOLD
        ws_is[f"{col}12"] = f"={col}10-{col}11"; ws_is[f"{col}12"].font = BOLD
        ws_is[f"{col}14"] = f"={col}12-{col}13"; ws_is[f"{col}14"].font = BOLD
        for r in range(5, 15):
            ws_is[f"{col}{r}"].number_format = "#,##0.0"

    # Cash Flow Statement
    ws_cf = wb.create_sheet("Cash Flow")
    header(ws_cf, "Cash Flow Statement", ["Line Item"] + PERIODS)
    for r, lbl, bld in [
        (5, "Net Income", False), (6, "Plus: D&A", False), (7, "Operating Cash Flow (OCF)", True),
        (8, "Less: Capital Expenditures", False), (9, "Free Cash Flow (FCF)", True),
        (10, "Less: Dividends Paid", False), (11, "Net Change in Cash", True),
    ]:
        ws_cf.cell(r, 1, lbl).font = BOLD if bld else BLACK

    hist_capex = [640.0, 705.0, 770.0]
    hist_div = [380.0, 450.0, 520.0]
    for i in range(len(PERIODS)):
        col = openpyxl.utils.get_column_letter(2 + i)
        ws_cf[f"{col}5"] = f"='Income Statement'!{col}14"; ws_cf[f"{col}5"].font = GREEN
        ws_cf[f"{col}6"] = f"='Income Statement'!{col}9"; ws_cf[f"{col}6"].font = GREEN
        ws_cf[f"{col}7"] = f"={col}5+{col}6"; ws_cf[f"{col}7"].font = BOLD
        if i < 3:
            ws_cf[f"{col}8"] = hist_capex[i]; ws_cf[f"{col}8"].font = BLUE
            ws_cf[f"{col}10"] = hist_div[i]; ws_cf[f"{col}10"].font = BLUE
        else:
            ws_cf[f"{col}8"] = f"='Income Statement'!{col}5*Assumptions!{col}9"; ws_cf[f"{col}8"].font = GREEN
            ws_cf[f"{col}10"] = f"={col}5*Assumptions!{col}11"; ws_cf[f"{col}10"].font = GREEN
        ws_cf[f"{col}9"] = f"={col}7-{col}8"; ws_cf[f"{col}9"].font = BOLD
        ws_cf[f"{col}11"] = f"={col}9-{col}10"; ws_cf[f"{col}11"].font = BOLD
        for r in range(5, 12):
            ws_cf[f"{col}{r}"].number_format = "#,##0.0"

    # Balance Sheet (perfectly balanced across all 8 periods)
    ws_bs = wb.create_sheet("Balance Sheet")
    header(ws_bs, "Balance Sheet (With Explicit 0.00 Balance Check)", ["Line Item"] + PERIODS)
    for r, lbl, bld in [
        (5, "Cash & Equivalents", False), (6, "Net PP&E", False), (7, "Other Assets", False),
        (8, "Total Assets", True), (10, "Accounts Payable & Accrued", False), (11, "Long-Term Debt", False),
        (12, "Total Liabilities", True), (13, "Shareholders Equity", True),
        (14, "Total Liabilities & Equity", True), (16, "Balance Check (Assets - L&E)", True),
    ]:
        ws_bs.cell(r, 1, lbl).font = BOLD if bld else BLACK

    for i in range(len(PERIODS)):
        col = openpyxl.utils.get_column_letter(2 + i)
        pcol = openpyxl.utils.get_column_letter(1 + i)
        if i == 0:
            ws_bs[f"{col}5"] = 2840.0; ws_bs[f"{col}5"].font = BLUE
            ws_bs[f"{col}6"] = 4500.0; ws_bs[f"{col}6"].font = BLUE
            ws_bs[f"{col}7"] = 2275.0; ws_bs[f"{col}7"].font = BLUE
            ws_bs[f"{col}10"] = 1000.0; ws_bs[f"{col}10"].font = BLUE
            ws_bs[f"{col}11"] = 2000.0; ws_bs[f"{col}11"].font = BLUE
            ws_bs[f"{col}13"] = 6615.0; ws_bs[f"{col}13"].font = BLUE
        else:
            ws_bs[f"{col}5"] = f"={pcol}5+'Cash Flow'!{col}11"; ws_bs[f"{col}5"].font = GREEN
            ws_bs[f"{col}6"] = f"={pcol}6+'Cash Flow'!{col}8-'Income Statement'!{col}9"; ws_bs[f"{col}6"].font = GREEN
            ws_bs[f"{col}7"] = f"={pcol}7"; ws_bs[f"{col}7"].font = BLACK
            ws_bs[f"{col}10"] = f"={pcol}10"; ws_bs[f"{col}10"].font = BLACK
            ws_bs[f"{col}11"] = f"={pcol}11"; ws_bs[f"{col}11"].font = BLACK
            ws_bs[f"{col}13"] = f"={pcol}13+'Income Statement'!{col}14-'Cash Flow'!{col}10"; ws_bs[f"{col}13"].font = GREEN

        ws_bs[f"{col}8"] = f"=SUM({col}5:{col}7)"; ws_bs[f"{col}8"].font = BOLD
        ws_bs[f"{col}12"] = f"=SUM({col}10:{col}11)"; ws_bs[f"{col}12"].font = BOLD
        ws_bs[f"{col}14"] = f"={col}12+{col}13"; ws_bs[f"{col}14"].font = BOLD
        ws_bs[f"{col}16"] = f"={col}8-{col}14"; ws_bs[f"{col}16"].font = BOLD
        for r in (5, 6, 7, 8, 10, 11, 12, 13, 14, 16):
            ws_bs[f"{col}{r}"].number_format = "#,##0.0"

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wb.save(out_path)
    print(f"Wrote {out_path} (4 linked tabs, 5-year forecast cap, 0.00 balance check).")

def main():
    p = argparse.ArgumentParser(description="Build linked 3-statement Excel model (three-statement-model.xlsx)")
    p.add_argument("--out", default="three-statement-model.xlsx", help="Output .xlsx path")
    args = p.parse_args()
    build(args.out)

if __name__ == "__main__":
    main()
