#!/usr/bin/env python3
"""build-returns-model: Buyout & public-equity holding-period returns model (Sources & Uses, Debt Schedule, IRR/MOIC bridge)."""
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
    add_cover_and_sources(wb, "Holding-Period & LBO Returns Model", "Sources & Uses, beginning-of-period debt schedule, IRR/MOIC attribution bridge, and dividend recap case.", "SAMPLE", [
        ("Entry EBITDA", "FY2026A", 1000.0, *NO_SOURCE),
        ("Entry Multiple", "Assumed", 10.0, *NO_SOURCE),
    ])
    ws = wb.create_sheet("Returns")
    add_banner(ws, "Sources & Uses, Debt Paydown & IRR/MOIC Attribution Bridge", "Units: USD millions (except x and %) | Forecast capped at 5 years | Zero circularity (BoP interest)", 7)
    ws["A4"] = "Transaction & Operating Inputs"; ws["A4"].font = F_BOLD
    for r, lbl, val, fmt in [
        (5, "Entry LTM EBITDA ($M)", 1000.0, FMT_USD), (6, "Entry EV / EBITDA", 10.0, FMT_MULT),
        (7, "Entry Debt / EBITDA", 4.0, FMT_MULT), (8, "Debt Interest Rate (%)", 0.065, FMT_PCT),
        (9, "Annual EBITDA Growth (%)", 0.07, FMT_PCT), (10, "FCF Conversion (% of EBITDA before int)", 0.65, FMT_PCT),
        (11, "Exit EV / EBITDA (Year 5)", 11.0, FMT_MULT), (12, "Dividend Recap Proceeds (Year 3, $M)", 0.0, FMT_USD),
    ]:
        ws.cell(r, 1, lbl).font = F_LBL; c = ws.cell(r, 2, val); c.font = F_IN; c.number_format = fmt

    ws["D4"] = "Sources & Uses ($M)"; ws["D4"].font = F_BOLD
    ws["D5"] = "Entry Enterprise Value"; ws["E5"] = "=B5*B6"; ws["E5"].font = F_FM_B; ws["E5"].number_format = FMT_USD
    ws["D6"] = "Entry Debt"; ws["E6"] = "=B5*B7"; ws["E6"].font = F_FM; ws["E6"].number_format = FMT_USD
    ws["D7"] = "Sponsor / Equity Check"; ws["E7"] = "=E5-E6"; ws["E7"].font = F_FM_B; ws["E7"].number_format = FMT_USD
    ws["D8"] = "Sources - Uses Check"; ws["E8"] = "=(E6+E7)-E5"; ws["E8"].font = F_FM_B; ws["E8"].number_format = FMT_USD

    for j, h in enumerate(["Debt & Cash Flow Schedule", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], 1):
        c = ws.cell(14, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for r, l in [(15, "EBITDA [forecast]"), (16, "Beginning Debt"), (17, "Interest Expense (BoP)"), (18, "Cash Available for Debt Paydown"), (19, "Ending Debt")]:
        ws.cell(r, 1, l).font = F_BOLD if r in (15, 19) else F_LBL
    for yr in range(1, 6):
        col = get_column_letter(1 + yr); pcol = get_column_letter(yr)
        ws[f"{col}15"] = f"=$B$5*(1+$B$9)" if yr == 1 else f"={pcol}15*(1+$B$9)"
        ws[f"{col}16"] = f"=$E$6" if yr == 1 else f"={pcol}19"
        ws[f"{col}17"] = f"={col}16*$B$8"
        ws[f"{col}18"] = f"=MAX(0,{col}15*$B$10-{col}17)"
        ws[f"{col}19"] = f"=MAX(0,{col}16-{col}18)" + ("+$B$12" if yr == 3 else "")
        for r in range(15, 20):
            ws[f"{col}{r}"].font = F_FM_B if r in (15, 19) else F_FM; ws[f"{col}{r}"].number_format = FMT_USD

    ws["A21"] = "Exit Valuation & Value-Creation Attribution Bridge [forecast]"; ws["A21"].font = F_BOLD
    for r, lbl, f, fmt in [
        (22, "Exit Enterprise Value (Year 5)", "=F15*B11", FMT_USD), (23, "Less: Ending Net Debt", "=F19", FMT_USD),
        (24, "Exit Equity Value + Dividends", "=B22-B23+B12", FMT_USD), (25, "MOIC (x)", "=IFERROR(B24/E7,0)", FMT_MULT),
        (26, "5-Year Equity IRR (%)", "=IFERROR((B24/E7)^(1/5)-1,0)", FMT_PCT),
        (27, "Bridge: EBITDA Growth Contribution ($M)", "=(F15-B5)*B6", FMT_USD),
        (28, "Bridge: Multiple Expansion Contribution ($M)", "=F15*(B11-B6)", FMT_USD),
        (29, "Bridge: Deleveraging & Dividends ($M)", "=(E6-F19)+B12", FMT_USD),
        (30, "Total Attribution Sum ($M)", "=SUM(B27:B29)", FMT_USD),
        (31, "Attribution Tie-Out Error ($M)", "=B30-(B24-E7)", FMT_USD),
    ]:
        ws.cell(r, 1, lbl).font = F_BOLD if r in (24, 25, 26, 30, 31) else F_LBL
        c = ws.cell(r, 2, f); c.font = F_FM_B if r in (24, 25, 26, 30, 31) else F_FM; c.number_format = fmt
    add_name(wb, "EQUITY_IRR", "Returns", "$B$26"); add_name(wb, "EQUITY_MOIC", "Returns", "$B$25")
    ws.column_dimensions["A"].width = 40; ws.column_dimensions["D"].width = 24
    for c in (2, 3, 5, 6): ws.column_dimensions[get_column_letter(c)].width = 15

    ws_chk = wb.create_sheet("Checks")
    add_banner(ws_chk, "Automated Model Integrity Checks", "All assertions must evaluate to TRUE.", 4)
    ws_chk["A4"] = "ALL_CHECKS_PASS"; ws_chk["A4"].font = F_BOLD; ws_chk["C4"] = "=AND(C6:C8)"; ws_chk["C4"].font = F_FM_B
    add_name(wb, "ALL_CHECKS_PASS", "Checks", "$C$4")
    for idx, (nm, f) in enumerate([("Sources = Uses", "=ABS(Returns!E8)<0.01"), ("Attribution Bridge Ties", "=ABS(Returns!B31)<0.01"), ("Positive MOIC", "=Returns!B25>0")], 6):
        ws_chk.cell(idx, 1, nm).font = F_LBL; ws_chk.cell(idx, 3, f).font = F_FM_B
    ws_chk.column_dimensions["A"].width = 36; ws_chk.column_dimensions["C"].width = 16
    finalize(wb, out_path, {"template": "returns-model"})

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Build Holding-Period & LBO Returns Excel workbook")
    p.add_argument("--out", default="returns-model.xlsx")
    build(p.parse_args().out)
