#!/usr/bin/env python3
"""build-five-year-forecast: Driver tree, 5-year forecast statements, ROIC/reinvestment, and Bear/Base/Bull scenario fan."""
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
    add_cover_and_sources(wb, "Five-Year Forecast & Capital Compounding Model", "Driver tree, 5-year forecast cap, ROIC & reinvestment fade, and scenario fan.", "SAMPLE", [
        ("FY0 Revenue & Invested Capital", "FY2026A", 15456.0, *NO_SOURCE),
    ])
    ws = wb.create_sheet("Forecast5Y")
    add_banner(ws, "Five-Year Operating Forecast & ROIC Compounding", "Units: USD millions (except % and per-share USD) | Horizon capped at 5 years | All forecast rows [forecast]", 8)
    ws["A4"] = "Selected Case (1=Bear, 2=Base, 3=Bull)"; ws["A4"].font = F_BOLD; ws["B4"] = 2; ws["B4"].font = F_IN_B
    add_name(wb, "CASE_SELECTOR", "Forecast5Y", "$B$4")

    for j, h in enumerate(["Line Item", "FY0A", "FY1E", "FY2E", "FY3E", "FY4E", "FY5E"], 1):
        c = ws.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    ws.cell(7, 1, "Base Revenue Growth Fade (%)").font = F_LBL
    for j, g in enumerate([0.09, 0.085, 0.08, 0.075, 0.07], 3):
        c = ws.cell(7, j, g); c.font = F_IN; c.number_format = FMT_PCT
    for r, l, b in [(8, "Case-Adjusted Growth (%) [forecast]", False), (9, "Revenue [forecast]", True), (10, "EBIT Margin (%) [forecast]", False), (11, "Operating Income (EBIT) [forecast]", True), (12, "NOPAT (21% tax) [forecast]", False), (13, "Net Reinvestment (25% of NOPAT)", False), (14, "Free Cash Flow (FCF) [forecast]", True), (15, "Invested Capital [forecast]", False), (16, "After-Tax ROIC (%) [forecast]", True)]:
        ws.cell(r, 1, l).font = F_BOLD if b else F_LBL

    ws["B9"] = 15456.0; ws["B9"].font = F_IN; ws["B9"].number_format = FMT_USD
    ws["B10"] = 0.22; ws["B10"].font = F_IN; ws["B10"].number_format = FMT_PCT
    ws["B11"] = "=B9*B10"; ws["B11"].font = F_FM_B; ws["B11"].number_format = FMT_USD
    ws["B12"] = "=B11*(1-0.21)"; ws["B12"].font = F_FM; ws["B12"].number_format = FMT_USD
    ws["B13"] = "=B12*0.25"; ws["B13"].font = F_FM; ws["B13"].number_format = FMT_USD
    ws["B14"] = "=B12-B13"; ws["B14"].font = F_FM_B; ws["B14"].number_format = FMT_USD
    ws["B15"] = 8075.0; ws["B15"].font = F_IN; ws["B15"].number_format = FMT_USD
    ws["B16"] = "=IFERROR(B12/B15,0)"; ws["B16"].font = F_FM_B; ws["B16"].number_format = FMT_PCT

    for j in range(3, 8):
        cl = get_column_letter(j); pcl = get_column_letter(j - 1)
        ws[f"{cl}8"] = f"={cl}7+CHOOSE($B$4,-0.03,0,0.03)"; ws[f"{cl}8"].font = F_FM; ws[f"{cl}8"].number_format = FMT_PCT
        ws[f"{cl}9"] = f"={pcl}9*(1+{cl}8)"; ws[f"{cl}9"].font = F_FM_B; ws[f"{cl}9"].number_format = FMT_USD
        ws[f"{cl}10"] = f"={pcl}10+CHOOSE($B$4,-0.005,0.002,0.006)"; ws[f"{cl}10"].font = F_FM; ws[f"{cl}10"].number_format = FMT_PCT
        ws[f"{cl}11"] = f"={cl}9*{cl}10"; ws[f"{cl}11"].font = F_FM_B; ws[f"{cl}11"].number_format = FMT_USD
        ws[f"{cl}12"] = f"={cl}11*(1-0.21)"; ws[f"{cl}12"].font = F_FM; ws[f"{cl}12"].number_format = FMT_USD
        ws[f"{cl}13"] = f"={cl}12*0.25"; ws[f"{cl}13"].font = F_FM; ws[f"{cl}13"].number_format = FMT_USD
        ws[f"{cl}14"] = f"={cl}12-{cl}13"; ws[f"{cl}14"].font = F_FM_B; ws[f"{cl}14"].number_format = FMT_USD
        ws[f"{cl}15"] = f"={pcl}15+{cl}13"; ws[f"{cl}15"].font = F_FM; ws[f"{cl}15"].number_format = FMT_USD
        ws[f"{cl}16"] = f"=IFERROR({cl}12/{cl}15,0)"; ws[f"{cl}16"].font = F_FM_B; ws[f"{cl}16"].number_format = FMT_PCT

    add_name(wb, "FY5_REVENUE", "Forecast5Y", "$G$9"); add_name(wb, "FY5_ROIC", "Forecast5Y", "$G$16")
    ws.column_dimensions["A"].width = 36
    for c in range(2, 8): ws.column_dimensions[get_column_letter(c)].width = 14

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C7)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    ws_chk.cell(6, 1, "Positive 5-Year Revenue & FCF").font = F_LBL; ws_chk.cell(6, 3, "=AND(MIN(Forecast5Y!B9:G9)>0,MIN(Forecast5Y!B14:G14)>0)").font = F_FM_B
    ws_chk.cell(7, 1, "Invested Capital Roll-Forward Ties").font = F_LBL; ws_chk.cell(7, 3, "=ABS((Forecast5Y!G15-Forecast5Y!B15)-SUM(Forecast5Y!C13:G13))<0.01").font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "five-year-forecast"})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build Five-Year Forecast Excel workbook")
    p.add_argument("--out", default="five-year-forecast.xlsx")
    build(p.parse_args().out)
