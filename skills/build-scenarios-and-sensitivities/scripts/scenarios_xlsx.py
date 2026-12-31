#!/usr/bin/env python3
"""build-scenarios-and-sensitivities: Scenario selector (CHOOSE), formula sensitivity grid, tornado, and implied solve."""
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
    add_cover_and_sources(wb, "Scenario & Sensitivity Pack", "Bear/Base/Bull CHOOSE selector, 5x5 formula sensitivity, tornado ranking, and implied solve.", "SAMPLE", [
        ("Base Revenue", "FY2026A", 15456.0, *NO_SOURCE),
        ("Current Share Price", "2026-12-31", 95.0, *NO_SOURCE),
    ])
    ws = wb.create_sheet("Scenarios")
    add_banner(ws, "Scenario Selector & Forecast Outputs", "Units: USD millions (except % and per-share USD) | Forecast labeled [forecast]", 7)
    ws["A4"] = "Selected Case (1=Bear, 2=Base, 3=Bull)"; ws["A4"].font = F_BOLD
    ws["B4"] = 2; ws["B4"].font = F_IN_B
    add_name(wb, "CASE_SELECTOR", "Scenarios", "$B$4")

    for j, h in enumerate(["Driver / Output", "Bear (1)", "Base (2)", "Bull (3)", "Selected Case"], 1):
        c = ws.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    rows = [
        (7, "Base Year Revenue ($M)", 15456.0, 15456.0, 15456.0, FMT_USD),
        (8, "5-Year Revenue CAGR (%)", 0.04, 0.08, 0.12, FMT_PCT),
        (9, "Year-5 EBIT Margin (%)", 0.18, 0.22, 0.26, FMT_PCT),
        (10, "Cash Tax Rate (%)", 0.22, 0.21, 0.20, FMT_PCT),
        (11, "Exit EV/EBIT Multiple", 14.0, 18.0, 22.0, FMT_MULT),
        (12, "WACC (%)", 0.10, 0.09, 0.08, FMT_PCT),
        (13, "Diluted Shares (M)", 444.0, 444.0, 444.0, FMT_DEC),
    ]
    for r, lbl, b1, b2, b3, fmt in rows:
        ws.cell(r, 1, lbl).font = F_LBL
        for j, v in enumerate((b1, b2, b3), 2):
            c = ws.cell(r, j, v); c.font = F_IN; c.number_format = fmt
        sc = ws.cell(r, 5, f"=CHOOSE($B$4,B{r},C{r},D{r})"); sc.font = F_FM_B; sc.number_format = fmt

    ws.cell(15, 1, "Year-5 Projected Revenue [forecast]").font = F_BOLD; ws.cell(15, 5, "=E7*(1+E8)^5").font = F_FM_B; ws.cell(15, 5).number_format = FMT_USD
    ws.cell(16, 1, "Year-5 Projected EBIT [forecast]").font = F_BOLD; ws.cell(16, 5, "=E15*E9").font = F_FM_B; ws.cell(16, 5).number_format = FMT_USD
    ws.cell(17, 1, "Implied Terminal EV [forecast]").font = F_BOLD; ws.cell(17, 5, "=E16*E11").font = F_FM_B; ws.cell(17, 5).number_format = FMT_USD
    ws.cell(18, 1, "PV of Terminal EV per Share [forecast]").font = F_BOLD; ws.cell(18, 5, "=(E17/(1+E12)^5)/E13").font = F_FM_B; ws.cell(18, 5).number_format = FMT_PS
    add_name(wb, "SELECTED_VALUE_PER_SHARE", "Scenarios", "$E$18")

    ws["A20"] = "Two-Way Sensitivity: PV per Share (Revenue CAGR rows vs Exit EV/EBIT cols) [forecast]"; ws["A20"].font = F_BOLD
    mults = [14.0, 16.0, 18.0, 20.0, 22.0]
    cagrs = [0.04, 0.06, 0.08, 0.10, 0.12]
    ws.cell(21, 1, "CAGR / Exit EV/EBIT").font = F_HDR; ws.cell(21, 1).fill = FILL_SUB
    for j, m in enumerate(mults, 2):
        c = ws.cell(21, j, m); c.font = F_IN_B; c.number_format = FMT_MULT
    for i, g in enumerate(cagrs, 22):
        gc = ws.cell(i, 1, g); gc.font = F_IN_B; gc.number_format = FMT_PCT
        for j in range(2, 7):
            cl = get_column_letter(j)
            c = ws.cell(i, j, f"=(($E$7*(1+$A{i})^5*$E$9*{cl}$21)/(1+$E$12)^5)/$E$13")
            c.font = F_FM; c.number_format = FMT_PS

    ws["A29"] = "Tornado Driver Impact Ranking (USD/share spread, High - Low) [forecast]"; ws["A29"].font = F_BOLD
    for j, h in enumerate(["Driver", "Low Output", "High Output", "Spread"], 1):
        c = ws.cell(30, j, h); c.font = F_HDR; c.fill = FILL_SUB
    tornado = [
        ("Revenue CAGR (4% to 12%)", "=((E7*(1+B8)^5*E9*E11)/(1+E12)^5)/E13", "=((E7*(1+D8)^5*E9*E11)/(1+E12)^5)/E13"),
        ("EBIT Margin (18% to 26%)", "=((E7*(1+E8)^5*B9*E11)/(1+E12)^5)/E13", "=((E7*(1+E8)^5*D9*E11)/(1+E12)^5)/E13"),
        ("Exit EV/EBIT (14x to 22x)", "=((E7*(1+E8)^5*E9*B11)/(1+E12)^5)/E13", "=((E7*(1+E8)^5*E9*D11)/(1+E12)^5)/E13"),
    ]
    for idx, (nm, lo_f, hi_f) in enumerate(tornado, 31):
        ws.cell(idx, 1, nm).font = F_LBL
        c1 = ws.cell(idx, 2, lo_f); c1.font = F_FM; c1.number_format = FMT_PS
        c2 = ws.cell(idx, 3, hi_f); c2.font = F_FM; c2.number_format = FMT_PS
        c3 = ws.cell(idx, 4, f"=C{idx}-B{idx}"); c3.font = F_FM_B; c3.number_format = FMT_PS

    ws.column_dimensions["A"].width = 38
    for c in range(2, 7): ws.column_dimensions[get_column_letter(c)].width = 15

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C8)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    for idx, (nm, f) in enumerate([
        ("Valid CASE_SELECTOR (1..3)", "=AND(Scenarios!B4>=1,Scenarios!B4<=3)"),
        ("Positive Selected Output", "=Scenarios!E18>0"),
        ("Bull > Bear Monotonic", "=Scenarios!F26>Scenarios!B22"),
    ], 6):
        ws_chk.cell(idx, 1, nm).font = F_LBL; ws_chk.cell(idx, 3, f).font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "scenarios-and-sensitivities"})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build Scenarios & Sensitivities Excel workbook")
    p.add_argument("--out", default="scenarios-and-sensitivities.xlsx")
    build(p.parse_args().out)
