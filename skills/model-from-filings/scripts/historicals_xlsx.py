#!/usr/bin/env python3
"""model-from-filings: Generate a BASELINE_STANDARD v1.0 5-year GAAP historicals workbook (historicals-from-filings.xlsx)."""
import argparse, datetime as dt, json, os, shutil, subprocess, tempfile
from pathlib import Path
try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.defined_name import DefinedName
except ImportError:
    openpyxl = None

if openpyxl is not None:
    F_TITLE = Font(name="Arial", size=13, bold=True, color="FFFFFF")
    F_SUB = Font(name="Arial", size=9, italic=True, color="FFFFFF")
    F_HDR = Font(name="Arial", size=10, bold=True, color="1F4E79")
    F_LBL = Font(name="Arial", size=10, color="000000")
    F_BOLD = Font(name="Arial", size=10, bold=True, color="000000")
    F_IN = Font(name="Arial", size=10, color="0000FF")
    F_IN_B = Font(name="Arial", size=10, bold=True, color="0000FF")
    F_FM = Font(name="Arial", size=10, color="000000")
    F_FM_B = Font(name="Arial", size=10, bold=True, color="000000")
    F_LK = Font(name="Arial", size=10, color="008000")
    F_NOTE = Font(name="Arial", size=9, italic=True, color="595959")
    FILL_NAVY = PatternFill("solid", fgColor="1F4E79")
    FILL_SUB = PatternFill("solid", fgColor="D9E1F2")
    FILL_TOT = PatternFill("solid", fgColor="F2F2F2")
    B_HDR = Border(bottom=Side(style="medium", color="1F4E79"))
    B_TOT = Border(top=Side(style="thin", color="808080"), bottom=Side(style="double", color="1F4E79"))
    FMT_USD = '$#,##0;($#,##0);"-"'
    FMT_DEC = '#,##0.0;(#,##0.0);"-"'
    FMT_PCT = '0.0%'
    FMT_MULT = '0.0"x"'
    FMT_PS = '$#,##0.00;($#,##0.00);"-"'

SAMPLE = "Invented sample data"
NO_SOURCE = (SAMPLE, "n/a", "Replace with your own input and its source")

def add_banner(ws, title, subtitle, ncols=7):
    ws.views.sheetView[0].showGridLines = True
    for c in range(1, ncols + 1):
        ws.cell(1, c).fill = FILL_NAVY
        ws.cell(2, c).fill = FILL_NAVY
    ws["A1"] = title; ws["A1"].font = F_TITLE
    ws["A2"] = subtitle; ws["A2"].font = F_SUB

def add_name(wb, name, sheet, cell_ref):
    wb.defined_names[name] = DefinedName(name, attr_text=f"'{sheet}'!{cell_ref}")

def add_cover_and_sources(wb, title, purpose, ticker, rows_src):
    ws_c = wb.active; ws_c.title = "Cover"
    add_banner(ws_c, title, f"Units: USD millions (unless noted) | As of {dt.date.today().isoformat()} | Not investment advice", 5)
    meta = [
        ("Model Purpose", purpose),
        ("Ticker / Subject", ticker),
        ("Standard", "investor-skills BASELINE_STANDARD v1.0 (Arial 10pt, Blue=Input, Black=Formula, Green=Link)"),
        ("Horizon Rule", "Forecasts capped at 5 years; beginning-of-period debt interest (zero circularity)"),
        ("Disclaimer", "Research and modeling template only. No buy, sell, or price-target advice."),
    ]
    for i, (k, v) in enumerate(meta, 4):
        ws_c.cell(i, 1, k).font = F_BOLD; ws_c.cell(i, 2, v).font = F_LBL
    ws_c.column_dimensions["A"].width = 24; ws_c.column_dimensions["B"].width = 76

    ws_s = wb.create_sheet("Sources")
    add_banner(ws_s, f"{ticker} — Primary Sources Ledger", "Every hardcoded input is traced to its filing or user-supplied source.", 6)
    for j, h in enumerate(["Metric", "Period", "Value", "Source / Form", "Date", "URL / Note"], 1):
        c = ws_s.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for i, r in enumerate(rows_src, 5):
        for j, v in enumerate(r, 1):
            ws_s.cell(i, j, v).font = F_LBL
    for col, w in [(1, 26), (2, 12), (3, 14), (4, 24), (5, 12), (6, 48)]:
        ws_s.column_dimensions[get_column_letter(col)].width = w

def finalize(wb, out_path, manifest_extra):
    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_p)
    if shutil.which("soffice"):
        tmp = Path(tempfile.mkdtemp(prefix="lo_w3_"))
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp), str(out_p)], check=True, capture_output=True, timeout=60)
        shutil.copy2(tmp / out_p.name, out_p)
        shutil.rmtree(tmp, ignore_errors=True)
    wb_v = openpyxl.load_workbook(out_p, data_only=True)
    chk = wb_v["Checks"]["C4"].value if "Checks" in wb_v.sheetnames else True
    manifest = {"workbook": out_p.name, "as_of": dt.date.today().isoformat(), "all_checks_pass": chk, **manifest_extra}
    out_p.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))

SAMPLE_DATA = {
    "company": "Sample Industrial Corp (Template)", "ticker": "SAMPLE", "currency": "USD",
    "source": SAMPLE, "periods": ["FY2022A", "FY2023A", "FY2024A", "FY2025A", "FY2026A"],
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
        "Revenue": "us-gaap:Revenues", "Cost of Revenue": "us-gaap:CostOfRevenue",
        "Operating Expenses": "us-gaap:OperatingExpenses", "Net Income": "us-gaap:NetIncomeLoss",
        "Operating Cash Flow": "us-gaap:NetCashProvidedByUsedInOperatingActivities",
        "Capital Expenditures": "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
        "Cash & Equivalents": "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "Total Debt": "us-gaap:LongTermDebt", "Shareholders Equity": "us-gaap:StockholdersEquity",
    },
}

def build_workbook(data, out_path):
    if openpyxl is None: raise SystemExit("openpyxl is required: pip install openpyxl")
    wb = openpyxl.Workbook()
    periods, tags, sample = data["periods"], data.get("tags") or {}, data is SAMPLE_DATA
    src_rows = [(k, periods[-1], v[-1], *NO_SOURCE) if sample else (k, periods[-1], v[-1], tags.get(k, "no tag given"), data.get("date"), data.get("source") or "no source given") for k, v in data["rows"].items()]
    add_cover_and_sources(wb, f"{data['company']} ({data['ticker']}) — 5-Year GAAP Historicals",
                          "Layout sample for a 5-year GAAP historicals workbook." if sample else "Historicals built from the figures in the input file. Sources and tags are as given there.", data["ticker"], src_rows)

    ws = wb.create_sheet("Historicals")
    add_banner(ws, f"{data['company']} ({data['ticker']}) — 5-Year Historicals", f"Units: {data.get('currency','USD')} millions (except %) | Blue = Input, Black = Formula", 2 + len(periods))
    for c, h in enumerate(["Line Item", "XBRL Tag / Formula"] + periods, 1):
        cell = ws.cell(4, c, h); cell.font = F_HDR; cell.fill = FILL_SUB; cell.border = B_HDR
        cell.alignment = Alignment(horizontal="right" if c > 2 else "left")

    row_idx, r = {}, 5
    def w_in(lbl, vals, tag):
        nonlocal r; row_idx[lbl] = r
        ws.cell(r, 1, lbl).font = F_LBL; ws.cell(r, 2, tag).font = F_NOTE
        for i, v in enumerate(vals):
            c = ws.cell(r, 3 + i, float(v)); c.font = F_IN; c.number_format = FMT_USD
        r += 1
    def w_fm(lbl, desc, fn, fmt=FMT_USD, bold=False):
        nonlocal r; row_idx[lbl] = r
        ws.cell(r, 1, lbl).font = F_BOLD if bold else F_LBL; ws.cell(r, 2, desc).font = F_NOTE
        for i in range(len(periods)):
            cl = get_column_letter(3 + i); pcl = get_column_letter(2 + i) if i > 0 else None
            c = ws.cell(r, 3 + i, fn(cl, pcl, i)); c.font = F_FM_B if bold else F_FM; c.number_format = fmt
            if bold: c.fill = FILL_TOT; c.border = B_TOT
        r += 1

    rows = data["rows"]
    w_in("Revenue", rows["Revenue"], tags.get("Revenue", "no tag given"))
    w_fm("Revenue Growth (%)", "YoY %", lambda c, p, i: "" if i == 0 else f"=IFERROR(({c}{row_idx['Revenue']}-{p}{row_idx['Revenue']})/{p}{row_idx['Revenue']},0)", FMT_PCT)
    w_in("Cost of Revenue", rows["Cost of Revenue"], tags.get("Cost of Revenue", "no tag given"))
    w_fm("Gross Profit", "Revenue - COGS", lambda c, p, i: f"={c}{row_idx['Revenue']}-{c}{row_idx['Cost of Revenue']}", FMT_USD, True)
    w_fm("Gross Margin (%)", "GP / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Gross Profit']}/{c}{row_idx['Revenue']},0)", FMT_PCT)
    w_in("Operating Expenses", rows["Operating Expenses"], tags.get("Operating Expenses", "no tag given"))
    w_fm("Operating Income (EBIT)", "GP - OpEx", lambda c, p, i: f"={c}{row_idx['Gross Profit']}-{c}{row_idx['Operating Expenses']}", FMT_USD, True)
    w_fm("Operating Margin (%)", "EBIT / Revenue", lambda c, p, i: f"=IFERROR({c}{row_idx['Operating Income (EBIT)']}/{c}{row_idx['Revenue']},0)", FMT_PCT)
    w_in("Net Income", rows["Net Income"], tags.get("Net Income", "no tag given"))
    w_in("Operating Cash Flow", rows["Operating Cash Flow"], tags.get("Operating Cash Flow", "no tag given"))
    w_in("Capital Expenditures", rows["Capital Expenditures"], tags.get("Capital Expenditures", "no tag given"))
    w_fm("Free Cash Flow (FCF)", "OCF - CapEx", lambda c, p, i: f"={c}{row_idx['Operating Cash Flow']}-{c}{row_idx['Capital Expenditures']}", FMT_USD, True)
    w_in("Cash & Equivalents", rows["Cash & Equivalents"], tags.get("Cash & Equivalents", "no tag given"))
    w_in("Total Debt", rows["Total Debt"], tags.get("Total Debt", "no tag given"))
    w_in("Shareholders Equity", rows["Shareholders Equity"], tags.get("Shareholders Equity", "no tag given"))
    w_fm("Invested Capital", "Debt + Equity - Cash", lambda c, p, i: f"={c}{row_idx['Total Debt']}+{c}{row_idx['Shareholders Equity']}-{c}{row_idx['Cash & Equivalents']}", FMT_USD)
    w_fm("Pre-Tax ROIC (%)", "EBIT / Invested Capital", lambda c, p, i: f"=IFERROR({c}{row_idx['Operating Income (EBIT)']}/{c}{row_idx['Invested Capital']},0)", FMT_PCT, True)

    last_col = get_column_letter(2 + len(periods))
    add_name(wb, "REV_LATEST", "Historicals", f"${last_col}${row_idx['Revenue']}")
    add_name(wb, "FCF_LATEST", "Historicals", f"${last_col}${row_idx['Free Cash Flow (FCF)']}")
    ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 44
    for i in range(len(periods)): ws.column_dimensions[get_column_letter(3 + i)].width = 14
    ws.freeze_panes = "C5"

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C7)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    ws_chk.cell(6, 1, "Positive Revenue All Periods").font = F_LBL; ws_chk.cell(6, 3, f"=MIN(Historicals!C{row_idx['Revenue']}:{last_col}{row_idx['Revenue']})>0").font = F_FM_B
    ws_chk.cell(7, 1, "Positive Equity All Periods").font = F_LBL; ws_chk.cell(7, 3, f"=MIN(Historicals!C{row_idx['Shareholders Equity']}:{last_col}{row_idx['Shareholders Equity']})>0").font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    wb["Sources"]["A2"] = "Latest period only. Tag, date and source are as given in the input file, and were not checked against a filing."
    if sample:
        wb["Sources"]["A2"] = "Replace every row with your own input and the filing or source it comes from."
        for ws in wb: ws["A2"] = f"{SAMPLE}: replace every input before use | {ws['A2'].value}"
    finalize(wb, out_path, {"template": "historicals-from-filings", "ticker": data["ticker"]})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build 5-year historicals Excel workbook (BASELINE_STANDARD v1.0)")
    p.add_argument("--out", default="historicals-from-filings.xlsx")
    given = p.add_mutually_exclusive_group(required=True)
    given.add_argument("--fixture", help="JSON file with the company's figures, in the shape that SKILL.md shows")
    given.add_argument("--sample", action="store_true", help="Write the layout with invented sample data, labeled as such")
    args = p.parse_args()
    build_workbook(json.load(open(args.fixture)) if args.fixture else SAMPLE_DATA, args.out)
