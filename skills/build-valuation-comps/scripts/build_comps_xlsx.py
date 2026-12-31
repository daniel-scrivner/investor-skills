#!/usr/bin/env python3
"""build-valuation-comps: Build normalized comparable valuation Excel workbook (comps.xlsx)."""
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
    SUB_FILL = PatternFill("solid", fgColor="F3F4F6")

PEERS = [
    ("Target Co (TGTX)", 95.0, 444.0, -2880.0, 15456.0, 4019.0, 3401.0, 2610.0, 2540.0),
    ("Peer A (PAA)", 64.0, 310.0, 1200.0, 12800.0, 2950.0, 2350.0, 1720.0, 1680.0),
    ("Peer B (PBB)", 112.0, 195.0, 450.0, 11400.0, 2850.0, 2400.0, 1810.0, 1790.0),
    ("Peer C (PCC)", 48.0, 520.0, 3100.0, 18900.0, 3980.0, 3120.0, 2190.0, 2050.0),
    ("Peer D (PDD)", 81.0, 260.0, -900.0, 10200.0, 2650.0, 2180.0, 1640.0, 1600.0),
]

def build(out_path):
    if openpyxl is None:
        raise SystemExit("openpyxl is required for Excel output: pip install openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Peer Comps"
    ws["A1"] = "Normalized Public Comparable Companies Table"
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="1F2937")
    ws["A2"] = "Units: USD millions (Price in USD, Multiples in x, Yields in %) | Blue = Input, Black = Formula"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")

    cols = [
        "Company", "Price", "Diluted Shares", "Market Cap", "Net Debt", "Enterprise Value",
        "LTM Revenue", "LTM EBITDA", "LTM EBIT", "LTM Net Income", "LTM FCF",
        "EV/Rev", "EV/EBITDA", "EV/EBIT", "P/E", "P/FCF", "FCF Yield"
    ]
    for c, h in enumerate(cols, 1):
        cell = ws.cell(4, c, h); cell.font = HDR_FONT; cell.fill = HDR_FILL
        cell.alignment = Alignment(horizontal="right" if c > 1 else "left")

    for idx, (name, px, sh, nd, rev, ebitda, ebit, ni, fcf) in enumerate(PEERS, 5):
        ws.cell(idx, 1, name).font = BOLD if idx == 5 else BLACK
        for col_i, val, fmt in [(2, px, "$#,##0.00"), (3, sh, "#,##0.0"), (5, nd, "#,##0.0"), (7, rev, "#,##0.0"), (8, ebitda, "#,##0.0"), (9, ebit, "#,##0.0"), (10, ni, "#,##0.0"), (11, fcf, "#,##0.0")]:
            c = ws.cell(idx, col_i, val); c.font = BLUE; c.number_format = fmt
        ws.cell(idx, 4, f"=B{idx}*C{idx}").number_format = "#,##0.0"
        ws.cell(idx, 6, f"=D{idx}+E{idx}").number_format = "#,##0.0"
        ws.cell(idx, 12, f"=IFERROR(F{idx}/G{idx},0)").number_format = "0.0x"
        ws.cell(idx, 13, f"=IFERROR(F{idx}/H{idx},0)").number_format = "0.0x"
        ws.cell(idx, 14, f"=IFERROR(F{idx}/I{idx},0)").number_format = "0.0x"
        ws.cell(idx, 15, f"=IFERROR(D{idx}/J{idx},0)").number_format = "0.0x"
        ws.cell(idx, 16, f"=IFERROR(D{idx}/K{idx},0)").number_format = "0.0x"
        ws.cell(idx, 17, f"=IFERROR(K{idx}/D{idx},0)").number_format = "0.0%"
        for col_i in (4, 6, 12, 13, 14, 15, 16, 17):
            ws.cell(idx, col_i).font = BOLD if idx == 5 else BLACK

    # Peer Summary Rows (rows 11-13, peers only rows 6:9)
    stats = [(11, "Peer Median", "MEDIAN"), (12, "Peer Average", "AVERAGE")]
    for r, lbl, fn in stats:
        ws.cell(r, 1, lbl).font = BOLD; ws.cell(r, 1).fill = SUB_FILL
        for col_i in range(12, 18):
            cl = openpyxl.utils.get_column_letter(col_i)
            c = ws.cell(r, col_i, f"={fn}({cl}6:{cl}9)")
            c.font = BOLD; c.fill = SUB_FILL
            c.number_format = "0.0%" if col_i == 17 else "0.0x"

    ws.cell(13, 1, "Target vs Peer Median (%)").font = BOLD
    for col_i in range(12, 18):
        cl = openpyxl.utils.get_column_letter(col_i)
        c = ws.cell(13, col_i, f"=IFERROR(({cl}5-{cl}11)/{cl}11,0)")
        c.font = BOLD; c.number_format = "+0.0%;-0.0%;0.0%"

    ws.column_dimensions["A"].width = 24
    for col_i in range(2, 18):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_i)].width = 13
    ws.freeze_panes = "B5"
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wb.save(out_path)
    print(f"Wrote {out_path} (Peer Comps + Median/Average + Target Spread, 100% dynamic formulas).")

def main():
    p = argparse.ArgumentParser(description="Build comparable valuation Excel workbook (comps.xlsx)")
    p.add_argument("--out", default="comps.xlsx", help="Output .xlsx path")
    args = p.parse_args()
    build(args.out)

if __name__ == "__main__":
    main()
