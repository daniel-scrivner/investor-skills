#!/usr/bin/env python3
"""model-from-filings: Generate an auditable 5-year historicals Excel workbook from SEC EDGAR XBRL or a JSON fixture."""
import argparse, json, os
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    openpyxl = None

if openpyxl is not None:
    BLUE = Font(name="Calibri", size=10, color="0000FF")
    BLACK = Font(name="Calibri", size=10, color="000000")
    BOLD = Font(name="Calibri", size=10, bold=True, color="000000")
    HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    TITLE_FONT = Font(name="Calibri", size=13, bold=True, color="1F2937")
    HDR_FILL = PatternFill("solid", fgColor="1F2937")
    SUB_FILL = PatternFill("solid", fgColor="F3F4F6")
    BORDER = Border(bottom=Side(border_style="thin", color="D1D5DB"))

SAMPLE_DATA = {
    "company": "Sample Industrial Corp (Template)",
    "ticker": "SAMPLE",
    "currency": "USD",
    "source": "Template fixture (supply --fixture <json> from SEC EDGAR companyfacts)",
    "periods": ["FY2022", "FY2023", "FY2024", "FY2025", "FY2026"],
    "rows": {
        "Revenue": [10000.0, 11200.0, 12544.0, 13924.0, 15456.0],
        "Cost of Revenue": [5800.0, 6440.0, 7150.0, 7867.0, 8655.0],
        "Operating Expenses": [2400.0, 2630.0, 2885.0, 3133.0, 3400.0],
        "Net Income": [1350.0, 1610.0, 1905.0, 2230.0, 2610.0],
        "Operating Cash Flow": [1820.0, 2140.0, 2490.0, 2875.0, 3310.0],
        "Capital Expenditures": [520.0, 580.0, 640.0, 705.0, 770.0],
        "Cash & Equivalents": [1600.0, 2150.0, 2840.0, 3690.0, 4680.0],
        "Total Debt": [2200.0, 2100.0, 2000.0, 1900.0, 1800.0],
        "Shareholders Equity": [5200.0, 6310.0, 7615.0, 9145.0, 10955.0],
    },
    "tags": {
        "Revenue": "us-gaap:Revenues",
        "Cost of Revenue": "us-gaap:CostOfRevenue",
        "Operating Expenses": "us-gaap:OperatingExpenses",
        "Net Income": "us-gaap:NetIncomeLoss",
        "Operating Cash Flow": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "Capital Expenditures": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "Cash & Equivalents": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "Total Debt": "us-gaap:LongTermDebt",
        "Shareholders Equity": "us-gaap:StockholdersEquity",
    },
}

def build_workbook(data, out_path):
    if openpyxl is None:
        raise SystemExit("openpyxl is required for Excel output: pip install openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Historicals"
    cur = data.get("currency", "USD")
    periods = data["periods"]
    ws["A1"] = f"{data['company']} ({data['ticker']}) — 5-Year GAAP Historicals"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = f"Units: {cur} millions (except % and ratios) | Source: {data['source']}"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")

    headers = ["Line Item", "XBRL Tag / Formula"] + periods
    for c, h in enumerate(headers, 1):
        cell = ws.cell(4, c, h)
        cell.font = HDR_FONT
        cell.fill = HDR_FILL
        cell.alignment = Alignment(horizontal="right" if c > 2 else "left")

    row_idx, r = {}, 5
    def write_input(label, vals, tag):
        nonlocal r
        row_idx[label] = r
        ws.cell(r, 1, label).font = BLACK
        ws.cell(r, 2, tag).font = Font(name="Calibri", size=9, color="6B7280")
        for i, v in enumerate(vals):
            cell = ws.cell(r, 3 + i, float(v))
            cell.font = BLUE
            cell.number_format = "#,##0.0"
        r += 1

    def write_formula(label, desc, formula_fn, fmt="#,##0.0", bold=False):
        nonlocal r
        row_idx[label] = r
        ws.cell(r, 1, label).font = BOLD if bold else BLACK
        ws.cell(r, 2, desc).font = Font(name="Calibri", size=9, color="6B7280")
        for i in range(len(periods)):
            col = openpyxl.utils.get_column_letter(3 + i)
            prev_col = openpyxl.utils.get_column_letter(2 + i) if i > 0 else None
            cell = ws.cell(r, 3 + i, formula_fn(col, prev_col, i))
            cell.font = BOLD if bold else BLACK
            cell.number_format = fmt
            if bold:
                cell.fill = SUB_FILL
                cell.border = BORDER
        r += 1

    rows, tags = data["rows"], data.get("tags", {})
    write_input("Revenue", rows["Revenue"], tags.get("Revenue", "Reported"))
    write_formula("Revenue Growth (%)", "YoY %", lambda c, p, i: "" if i == 0 else f"=IFERROR(({c}{row_idx['Revenue']}-{p}{row_idx['Revenue']})/{p}{row_idx['Revenue']},0)", "0.0%")
    write_input("Cost of Revenue", rows["Cost of Revenue"], tags.get("Cost of Revenue", "Reported"))
    write_formula("Gross Profit", "Revenue - Cost of Revenue", lambda c, p, i: f"={c}{row_idx['Revenue']}-{c}{row_idx['Cost of Revenue']}", "#,##0.0", True)
    write_formula("Gross Margin (%)", "Gross Profit / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Gross Profit']}/{c}{row_idx['Revenue']},0)", "0.0%")
    write_input("Operating Expenses", rows["Operating Expenses"], tags.get("Operating Expenses", "Reported"))
    write_formula("Operating Income (EBIT)", "Gross Profit - OpEx", lambda c, p, i: f"={c}{row_idx['Gross Profit']}-{c}{row_idx['Operating Expenses']}", "#,##0.0", True)
    write_formula("Operating Margin (%)", "EBIT / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Operating Income (EBIT)']}/{c}{row_idx['Revenue']},0)", "0.0%")
    write_input("Net Income", rows["Net Income"], tags.get("Net Income", "Reported"))
    write_formula("Net Margin (%)", "Net Income / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Net Income']}/{c}{row_idx['Revenue']},0)", "0.0%")
    write_input("Operating Cash Flow", rows["Operating Cash Flow"], tags.get("Operating Cash Flow", "Reported"))
    write_input("Capital Expenditures", rows["Capital Expenditures"], tags.get("Capital Expenditures", "Reported"))
    write_formula("Free Cash Flow (FCF)", "OCF - CapEx", lambda c, p, i: f"={c}{row_idx['Operating Cash Flow']}-{c}{row_idx['Capital Expenditures']}", "#,##0.0", True)
    write_formula("FCF Margin (%)", "FCF / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Free Cash Flow (FCF)']}/{c}{row_idx['Revenue']},0)", "0.0%")
    write_input("Cash & Equivalents", rows["Cash & Equivalents"], tags.get("Cash & Equivalents", "Reported"))
    write_input("Total Debt", rows["Total Debt"], tags.get("Total Debt", "Reported"))
    write_formula("Net Debt", "Total Debt - Cash", lambda c, p, i: f"={c}{row_idx['Total Debt']}-{c}{row_idx['Cash & Equivalents']}", "#,##0.0")
    write_input("Shareholders Equity", rows["Shareholders Equity"], tags.get("Shareholders Equity", "Reported"))
    write_formula("Invested Capital", "Debt + Equity - Cash", lambda c, p, i: f"={c}{row_idx['Total Debt']}+{c}{row_idx['Shareholders Equity']}-{c}{row_idx['Cash & Equivalents']}", "#,##0.0")
    write_formula("Pre-Tax ROIC (%)", "EBIT / Invested Capital", lambda c, p, i: f"=IFERROR({c}{row_idx['Operating Income (EBIT)']}/{c}{row_idx['Invested Capital']},0)", "0.0%", True)
    write_formula("ROE (%)", "Net Income / Equity", lambda c, p, i: f"=IFERROR({c}{row_idx['Net Income']}/{c}{row_idx['Shareholders Equity']},0)", "0.0%")

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 44
    for i in range(len(periods)):
        ws.column_dimensions[openpyxl.utils.get_column_letter(3 + i)].width = 14
    ws.freeze_panes = "C5"
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wb.save(out_path)
    print(f"Wrote {out_path} ({len(periods)} periods, 100% dynamic derived formulas).")

def main():
    p = argparse.ArgumentParser(description="Build 5-year historicals Excel workbook (historicals-from-filings.xlsx)")
    p.add_argument("--out", default="historicals-from-filings.xlsx", help="Output .xlsx path")
    p.add_argument("--fixture", help="Optional JSON fixture path (defaults to built-in template fixture)")
    args = p.parse_args()
    data = json.load(open(args.fixture)) if args.fixture else SAMPLE_DATA
    build_workbook(data, args.out)

if __name__ == "__main__":
    main()
