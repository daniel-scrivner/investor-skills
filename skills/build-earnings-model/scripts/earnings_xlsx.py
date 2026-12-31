#!/usr/bin/env python3
"""build-earnings-model: Quarterly income statement, GAAP vs Adjusted bridge, guidance vs actual, and beat/miss log."""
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

def build(out_path):
    if openpyxl is None: raise SystemExit("openpyxl is required: pip install openpyxl")
    wb = openpyxl.Workbook()
    add_cover_and_sources(wb, "Quarterly Earnings & Guidance Model", "Standalone quarterly GAAP vs Adjusted results, guidance vs actual, and beat/miss log.", "SAMPLE", [
        ("Quarterly Revenue & EPS", "Q1-Q4 FY2026", 15456.0, *NO_SOURCE),
    ])
    ws = wb.create_sheet("Quarterly")
    add_banner(ws, "Standalone Quarterly Earnings & Guidance Tracker", "Units: USD millions (EPS in USD) | Standalone 3-month quarters | GAAP before Adjusted", 7)
    for j, h in enumerate(["Metric", "Q1A", "Q2A", "Q3A", "Q4A", "FY Total"], 1):
        c = ws.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for r, lbl, vals, fmt in [
        (5, "GAAP Revenue [reported]", [3620.0, 3810.0, 3940.0, 4086.0], FMT_USD),
        (6, "GAAP Operating Income [reported]", [780.0, 835.0, 870.0, 916.0], FMT_USD),
        (7, "GAAP Diluted EPS [reported]", [1.35, 1.44, 1.51, 1.58], FMT_PS),
        (8, "Non-GAAP Add-Backs (SBC + Amort)", [95.0, 98.0, 102.0, 105.0], FMT_USD),
        (10, "Prior Management Revenue Guidance (Mid)", [3580.0, 3790.0, 3920.0, 4040.0], FMT_USD),
    ]:
        ws.cell(r, 1, lbl).font = F_LBL
        for j, v in enumerate(vals, 2): c = ws.cell(r, j, v); c.font = F_IN; c.number_format = fmt
        tot = ws.cell(r, 6, f"=SUM(B{r}:E{r})"); tot.font = F_FM_B; tot.number_format = fmt

    ws.cell(9, 1, "Non-GAAP Operating Income [calculated]").font = F_BOLD
    ws.cell(11, 1, "Revenue Beat / (Miss) vs Guidance (%)").font = F_BOLD
    ws.cell(12, 1, "GAAP Operating Margin (%)").font = F_BOLD
    for j in range(2, 7):
        cl = get_column_letter(j)
        c9 = ws.cell(9, j, f"={cl}6+{cl}8"); c9.font = F_FM_B; c9.number_format = FMT_USD
        c11 = ws.cell(11, j, f"=IFERROR(({cl}5-{cl}10)/{cl}10,0)"); c11.font = F_FM_B; c11.number_format = FMT_PCT
        c12 = ws.cell(12, j, f"=IFERROR({cl}6/{cl}5,0)"); c12.font = F_FM; c12.number_format = FMT_PCT
    add_name(wb, "FY_GAAP_REVENUE", "Quarterly", "$F$5")
    ws.column_dimensions["A"].width = 40
    for c in range(2, 7): ws.column_dimensions[get_column_letter(c)].width = 14

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C7)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    ws_chk.cell(6, 1, "Sum of 4 Quarters Ties to FY Total").font = F_LBL; ws_chk.cell(6, 3, "=ABS(SUM(Quarterly!B5:E5)-Quarterly!F5)<0.01").font = F_FM_B
    ws_chk.cell(7, 1, "Positive Quarterly Revenue").font = F_LBL; ws_chk.cell(7, 3, "=MIN(Quarterly!B5:E5)>0").font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "earnings-model"})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build Quarterly Earnings Excel workbook")
    p.add_argument("--out", default="earnings-model.xlsx")
    build(p.parse_args().out)
