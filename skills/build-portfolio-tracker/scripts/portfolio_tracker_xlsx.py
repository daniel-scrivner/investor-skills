#!/usr/bin/env python3
"""build-portfolio-tracker: Local holdings tracker (.xlsx + Google Sheets GOOGLEFINANCE variant). Zero brokerage logins."""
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
    add_banner(ws_s, f"{ticker} — Primary Sources Ledger", "Replace every row with your own input and the filing or source it comes from.", 6)
    for j, h in enumerate(["Metric", "Period", "Value", "Source / Form", "Date", "URL / Note"], 1):
        c = ws_s.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for i, r in enumerate(rows_src, 5):
        for j, v in enumerate(r, 1):
            ws_s.cell(i, j, v).font = F_LBL
    for col, w in [(1, 26), (2, 12), (3, 14), (4, 24), (5, 12), (6, 48)]:
        ws_s.column_dimensions[get_column_letter(col)].width = w

def finalize(wb, out_path, manifest_extra):
    out_p = Path(out_path)
    for ws in wb: ws["A2"] = f"{SAMPLE}: replace every input before use | {ws['A2'].value}"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_p)
    if shutil.which("soffice") and not manifest_extra.get("skip_lo"):
        tmp = Path(tempfile.mkdtemp(prefix="lo_w3_"))
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp), str(out_p)], check=True, capture_output=True, timeout=60)
        shutil.copy2(tmp / out_p.name, out_p)
        shutil.rmtree(tmp, ignore_errors=True)
    wb_v = openpyxl.load_workbook(out_p, data_only=True)
    chk = wb_v["Checks"]["C4"].value if "Checks" in wb_v.sheetnames else True
    manifest = {"workbook": out_p.name, "as_of": dt.date.today().isoformat(), "all_checks_pass": chk, **manifest_extra}
    out_p.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))

SAMPLE_LOTS = [
    ("COST", "Consumer Staples", 50.0, 620.0, 920.0, 4.64),
    ("MSFT", "Technology", 120.0, 310.0, 445.0, 3.32),
    ("BRK.B", "Financials", 90.0, 355.0, 465.0, 0.0),
    ("ASML", "Semiconductors", 35.0, 740.0, 810.0, 6.40),
]

def build(out_path, gsheets=False):
    if openpyxl is None: raise SystemExit("openpyxl is required: pip install openpyxl")
    wb = openpyxl.Workbook()
    add_cover_and_sources(wb, "Local Portfolio Tracker" + (" (Google Sheets)" if gsheets else ""),
                          "Tracks lots, weights, cost basis, unrealized gains, and annual dividend income locally. Zero uploads.", "PORTFOLIO", [
        ("Holdings Lots", "2026-12-31", len(SAMPLE_LOTS), *NO_SOURCE),
    ])
    ws = wb.create_sheet("Positions")
    add_banner(ws, "Portfolio Holdings, Weights & Unrealized Gains", "Units: USD | Local tracking only | Not investment advice", 10)
    hdrs = ["Ticker", "Sector", "Shares", "Cost Basis / Sh", "Current Price", "Cost Basis ($)", "Market Value ($)", "Weight (%)", "Unrealized Gain ($)", "Annual Income ($)"]
    for j, h in enumerate(hdrs, 1):
        c = ws.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR

    last_r = 4 + len(SAMPLE_LOTS)
    tr = last_r + 1
    for idx, (tkr, sec, sh, cb, px, div) in enumerate(SAMPLE_LOTS, 5):
        ws.cell(idx, 1, tkr).font = F_BOLD; ws.cell(idx, 2, sec).font = F_LBL
        c3 = ws.cell(idx, 3, sh); c3.font = F_IN; c3.number_format = FMT_DEC
        c4 = ws.cell(idx, 4, cb); c4.font = F_IN; c4.number_format = FMT_PS
        c5 = ws.cell(idx, 5, f'=IFERROR(GOOGLEFINANCE(A{idx},"price"),{px})' if gsheets else px)
        c5.font = F_FM if gsheets else F_IN; c5.number_format = FMT_PS
        c6 = ws.cell(idx, 6, f"=C{idx}*D{idx}"); c6.font = F_FM; c6.number_format = FMT_USD
        c7 = ws.cell(idx, 7, f"=C{idx}*E{idx}"); c7.font = F_FM_B; c7.number_format = FMT_USD
        c8 = ws.cell(idx, 8, "=IFERROR(G" + str(idx) + "/$G$" + str(tr) + ",0)"); c8.font = F_FM; c8.number_format = FMT_PCT
        c9 = ws.cell(idx, 9, f"=G{idx}-F{idx}"); c9.font = F_FM; c9.number_format = FMT_USD
        c10 = ws.cell(idx, 10, f"=C{idx}*{div}"); c10.font = F_FM; c10.number_format = FMT_USD

    ws.cell(tr, 1, "Total Portfolio").font = F_BOLD
    for col_i, fmt in [(6, FMT_USD), (7, FMT_USD), (8, FMT_PCT), (9, FMT_USD), (10, FMT_USD)]:
        cl = get_column_letter(col_i)
        c = ws.cell(tr, col_i, f"=SUM({cl}5:{cl}{last_r})"); c.font = F_FM_B; c.fill = FILL_TOT; c.border = B_TOT; c.number_format = fmt
    add_name(wb, "PORTFOLIO_VALUE", "Positions", "$G$" + str(tr))
    for c in range(1, 11): ws.column_dimensions[get_column_letter(c)].width = 16

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C7)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    ws_chk.cell(6, 1, "Weights Sum to 100%").font = F_LBL; ws_chk.cell(6, 3, f"=ABS(Positions!H{tr}-1)<0.001").font = F_FM_B
    ws_chk.cell(7, 1, "Gain = Market Value - Cost Basis").font = F_LBL; ws_chk.cell(7, 3, f"=ABS(Positions!I{tr}-(Positions!G{tr}-Positions!F{tr}))<0.01").font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "portfolio-tracker-gsheets" if gsheets else "portfolio-tracker", "skip_lo": gsheets})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build Portfolio Tracker Excel/Google Sheets workbook")
    p.add_argument("--out", default="portfolio-tracker.xlsx")
    p.add_argument("--gsheets", action="store_true", help="Use GOOGLEFINANCE formulas for Google Sheets")
    args = p.parse_args()
    build(args.out, args.gsheets)
