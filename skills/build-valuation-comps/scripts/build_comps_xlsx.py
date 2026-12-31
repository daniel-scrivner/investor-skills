#!/usr/bin/env python3
"""build-valuation-comps: Build BASELINE_STANDARD v1.0 comparable valuation workbook (comps.xlsx)."""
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

PEERS = [
    ("Target Co (TGTX)", 95.0, 444.0, -2880.0, 15456.0, 4019.0, 3401.0, 2610.0, 2540.0),
    ("Peer A (PAA)", 64.0, 310.0, 1200.0, 12800.0, 2950.0, 2350.0, 1720.0, 1680.0),
    ("Peer B (PBB)", 112.0, 195.0, 450.0, 11400.0, 2850.0, 2400.0, 1810.0, 1790.0),
    ("Peer C (PCC)", 48.0, 520.0, 3100.0, 18900.0, 3980.0, 3120.0, 2190.0, 2050.0),
    ("Peer D (PDD)", 81.0, 260.0, -900.0, 10200.0, 2650.0, 2180.0, 1640.0, 1600.0),
]

def build(out_path):
    if openpyxl is None: raise SystemExit("openpyxl is required: pip install openpyxl")
    wb = openpyxl.Workbook()
    src_rows = [(p[0], "LTM FY2026", p[4], *NO_SOURCE) for p in PEERS]
    add_cover_and_sources(wb, "Normalized Public Comparable Companies", "GAAP/IFRS normalized peer comps with formula multiples, median/quartiles, and target spread.", "TGTX", src_rows)

    ws = wb.create_sheet("Peer Comps")
    add_banner(ws, "Normalized Public Comparable Companies Table", "Units: USD millions (Price in USD, Multiples in x, Yields in %) | Blue = Input, Black = Formula", 17)
    cols = ["Company", "Price", "Diluted Sh", "Market Cap", "Net Debt", "EV", "LTM Rev", "LTM EBITDA", "LTM EBIT", "LTM NI", "LTM FCF", "EV/Rev", "EV/EBITDA", "EV/EBIT", "P/E", "P/FCF", "FCF Yield"]
    for c, h in enumerate(cols, 1):
        cell = ws.cell(4, c, h); cell.font = F_HDR; cell.fill = FILL_SUB; cell.border = B_HDR
        cell.alignment = Alignment(horizontal="right" if c > 1 else "left")

    for idx, (name, px, sh, nd, rev, ebitda, ebit, ni, fcf) in enumerate(PEERS, 5):
        ws.cell(idx, 1, name).font = F_BOLD if idx == 5 else F_LBL
        for ci, val, fmt in [(2, px, FMT_PS), (3, sh, FMT_DEC), (5, nd, FMT_USD), (7, rev, FMT_USD), (8, ebitda, FMT_USD), (9, ebit, FMT_USD), (10, ni, FMT_USD), (11, fcf, FMT_USD)]:
            c = ws.cell(idx, ci, val); c.font = F_IN; c.number_format = fmt
        ws.cell(idx, 4, f"=B{idx}*C{idx}").number_format = FMT_USD
        ws.cell(idx, 6, f"=D{idx}+E{idx}").number_format = FMT_USD
        ws.cell(idx, 12, f"=IFERROR(F{idx}/G{idx},0)").number_format = FMT_MULT
        ws.cell(idx, 13, f"=IFERROR(F{idx}/H{idx},0)").number_format = FMT_MULT
        ws.cell(idx, 14, f"=IFERROR(F{idx}/I{idx},0)").number_format = FMT_MULT
        ws.cell(idx, 15, f"=IFERROR(D{idx}/J{idx},0)").number_format = FMT_MULT
        ws.cell(idx, 16, f"=IFERROR(D{idx}/K{idx},0)").number_format = FMT_MULT
        ws.cell(idx, 17, f"=IFERROR(K{idx}/D{idx},0)").number_format = FMT_PCT
        for ci in (4, 6, 12, 13, 14, 15, 16, 17): ws.cell(idx, ci).font = F_FM_B if idx == 5 else F_FM

    for r, lbl, fn in [(11, "Peer Median", "MEDIAN"), (12, "Peer Average", "AVERAGE")]:
        ws.cell(r, 1, lbl).font = F_BOLD; ws.cell(r, 1).fill = FILL_TOT
        for ci in range(12, 18):
            cl = get_column_letter(ci)
            c = ws.cell(r, ci, f"={fn}({cl}6:{cl}9)"); c.font = F_FM_B; c.fill = FILL_TOT; c.border = B_TOT
            c.number_format = FMT_PCT if ci == 17 else FMT_MULT
    ws.cell(13, 1, "Target vs Peer Median (%)").font = F_BOLD
    for ci in range(12, 18):
        cl = get_column_letter(ci)
        c = ws.cell(13, ci, f"=IFERROR(({cl}5-{cl}11)/{cl}11,0)"); c.font = F_FM_B; c.number_format = "+0.0%;-0.0%;0.0%"
    add_name(wb, "PEER_MEDIAN_EV_EBIT", "Peer Comps", "$N$11")
    ws.column_dimensions["A"].width = 22
    for ci in range(2, 18): ws.column_dimensions[get_column_letter(ci)].width = 12
    ws.freeze_panes = "B5"

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C7)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    ws_chk.cell(6, 1, "Positive EV Across All Peers").font = F_LBL; ws_chk.cell(6, 3, "=MIN('Peer Comps'!F5:F9)>0").font = F_FM_B
    ws_chk.cell(7, 1, "Positive Peer Median EV/EBIT").font = F_LBL; ws_chk.cell(7, 3, "='Peer Comps'!N11>0").font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "comps"})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build comparable valuation Excel workbook (BASELINE_STANDARD v1.0)")
    p.add_argument("--out", default="comps.xlsx")
    build(p.parse_args().out)
