#!/usr/bin/env python3
"""annual-five-year-sector-model: BASELINE_STANDARD v1.0 annual bottom-up five-year sector model (.xlsx), EXAMPLE data only.
Inspired by public descriptions by David Giroux (T. Rowe Price). Independent teaching template, not his proprietary model."""
import argparse, datetime as dt, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
except ImportError:  # --help still works without openpyxl
    openpyxl = None

FONT = "Arial"
UNITS = "Units: per-share figures in USD per share; returns and growth in %; multiples in x; index weights in % of index."
EXNOTE = "EXAMPLE DATA - illustrative placeholders only. Not real company figures, not forecasts, not investment advice."

SECTORS = [
    ("Utilities", "Sector together", -0.02, 0.02, -2.0, 2.0, "Giroux says utilities, energy and real estate are reviewed together as sectors."),
    ("Energy", "Sector together", -0.04, 0.04, -2.0, 2.0, "Sector-together treatment per Giroux (Excess Returns, Jun 2025)."),
    ("Real Estate", "Sector together", -0.02, 0.02, -2.0, 2.0, "Sector-together treatment per Giroux (Excess Returns, Jun 2025)."),
    ("Health Care", "Company by company", -0.03, 0.03, -3.0, 3.0, "Preliminary IRR per company."),
    ("Information Technology", "Company by company", -0.05, 0.04, -4.0, 3.0, "Preliminary IRR per company."),
    ("Industrials", "Company by company", -0.04, 0.03, -3.0, 2.0, "Preliminary IRR per company."),
    ("Consumer Staples", "Company by company", -0.02, 0.02, -2.0, 2.0, "Preliminary IRR per company."),
    ("Financials", "Company by company", -0.04, 0.03, -2.0, 2.0, "Preliminary IRR per company."),
]
COMPANIES = [
    ("EX-UT1", "Example Utility A", "Utilities", 80.00, 4.00, 2.20, 1.50, 0.080, 18.0, 0.070, 0.070, 22.0, 3.0, "Regulated; predictable"),
    ("EX-UT2", "Example Utility B", "Utilities", 60.00, 3.20, 1.80, 0.90, 0.070, 17.0, 0.060, 0.060, 21.0, 2.0, "Regulated"),
    ("EX-UT3", "Example Utility C", "Utilities", 45.00, 2.60, 1.30, 0.60, 0.060, 16.0, 0.050, 0.050, 20.0, 1.5, "Regulated"),
    ("EX-EN1", "Example Energy A", "Energy", 110.00, 9.00, 3.80, 10.00, 0.030, 12.0, 0.030, 0.030, 9.0, 4.0, "Commodity cyclical"),
    ("EX-EN2", "Example Energy B", "Energy", 70.00, 6.50, 2.00, 7.50, 0.020, 11.0, 0.020, 0.020, 8.5, 2.5, "Commodity cyclical"),
    ("EX-RE1", "Example REIT A", "Real Estate", 130.00, 7.00, 4.50, 7.20, 0.040, 18.0, 0.040, 0.040, 17.0, 2.0, "EPS stands for FFO/share for REITs"),
    ("EX-RE2", "Example REIT B", "Real Estate", 90.00, 5.00, 3.60, 5.10, 0.030, 17.0, 0.030, 0.030, 16.0, 1.5, "EPS stands for FFO/share for REITs"),
    ("EX-HC1", "Example Health A", "Health Care", 100.00, 6.00, 1.20, 6.50, 0.110, 19.0, 0.090, 0.110, 18.0, 3.5, "Tools; GARP"),
    ("EX-HC2", "Example Health B", "Health Care", 150.00, 8.00, 2.40, 8.20, 0.070, 16.0, 0.060, 0.070, 15.0, 3.0, "Managed care"),
    ("EX-HC3", "Example Health C", "Health Care", 55.00, 3.00, 0.00, 3.40, 0.130, 22.0, 0.000, 0.130, 20.0, 1.0, "No dividend"),
    ("EX-IT1", "Example Tech A", "Information Technology", 300.00, 12.00, 3.00, 13.00, 0.120, 28.0, 0.100, 0.120, 26.0, 6.0, "Cloud"),
    ("EX-IT2", "Example Tech B", "Information Technology", 220.00, 6.00, 0.50, 6.20, 0.150, 32.0, 0.100, 0.150, 30.0, 5.0, "Semis"),
    ("EX-IT3", "Example Tech C", "Information Technology", 180.00, 5.00, 0.00, 5.50, 0.090, 30.0, 0.000, 0.090, 28.0, 2.0, "Software"),
    ("EX-IN1", "Example Industrial A", "Industrials", 140.00, 7.00, 1.60, 7.10, 0.080, 20.0, 0.070, 0.080, 19.0, 2.5, ""),
    ("EX-IN2", "Example Industrial B", "Industrials", 95.00, 4.00, 1.00, 4.20, 0.060, 19.0, 0.050, 0.060, 18.0, 1.5, ""),
    ("EX-CS1", "Example Staples A", "Consumer Staples", 65.00, 3.00, 2.00, 3.10, 0.040, 24.0, 0.040, 0.040, 23.0, 2.0, "Low growth, high multiple"),
    ("EX-CS2", "Example Staples B", "Consumer Staples", 50.00, 2.80, 1.70, 2.90, 0.030, 20.0, 0.030, 0.030, 19.0, 1.5, ""),
    ("EX-FI1", "Example Financial A", "Financials", 120.00, 10.00, 3.00, 0.00, 0.060, 13.0, 0.060, 0.000, 0.0, 3.0, "FCF not meaningful for banks; P/E basis only"),
    ("EX-FI2", "Example Financial B", "Financials", 75.00, 6.00, 2.20, 0.00, 0.050, 12.0, 0.050, 0.000, 0.0, 2.0, "FCF not meaningful for banks; P/E basis only"),
]
YEARS = 5
BASE_YEAR = 2026


def hdr(ws, row, labels, widths=None):
    for i, lab in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=lab)
        c.font = F_HDR; c.fill = SUB; c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = Border(bottom=MED)
    ws.row_dimensions[row].height = 45
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w


def title(ws, text):
    ws["A1"] = text; ws["A1"].font = F_TITLE; ws["A1"].fill = NAVY
    ws["A2"] = EXNOTE; ws["A2"].font = F_EX


def build(path):
    global Workbook, Alignment, Border, Font, PatternFill, Side, get_column_letter, DefinedName, BarChart, Reference, ArrayFormula, Comment
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
        from openpyxl.workbook.defined_name import DefinedName
        from openpyxl.chart import BarChart, Reference
        from openpyxl.worksheet.formula import ArrayFormula
        from openpyxl.comments import Comment
    except ImportError:
        raise SystemExit("openpyxl is required to write .xlsx files: pip install openpyxl")
    global FONT, F_TITLE, F_HDR, F_TXT, F_BOLD, F_IN, F_CALC, F_LINK, F_NOTE, F_EX, NAVY, GREY, SUB, INFILL, MED, PCT, NUM, PX, MULT
    FONT = "Arial"
    F_TITLE = Font(name=FONT, size=13, bold=True, color="FFFFFF")
    F_HDR = Font(name=FONT, size=9, bold=True, color="1F4E79")
    F_TXT = Font(name=FONT, size=10)
    F_BOLD = Font(name=FONT, size=10, bold=True)
    F_IN = Font(name=FONT, size=10, color="0000FF")
    F_CALC = Font(name=FONT, size=10, color="000000")
    F_LINK = Font(name=FONT, size=10, color="008000")
    F_NOTE = Font(name=FONT, size=9, italic=True, color="595959")
    F_EX = Font(name=FONT, size=11, bold=True, color="C00000")
    NAVY = PatternFill("solid", fgColor="1F4E79")
    GREY = PatternFill("solid", fgColor="F2F2F2")
    SUB = PatternFill("solid", fgColor="D9E1F2")
    INFILL = PatternFill("solid", fgColor="FFF2CC")
    MED = Side(style="medium", color="1F4E79")
    PCT = "0.0%"
    NUM = '#,##0.00;(#,##0.00);"-"'
    PX = '$#,##0.00;($#,##0.00);"-"'
    MULT = '0.0"x"'

    wb = Workbook()
    n = len(COMPANIES)
    first, last = 6, 5 + n
    ns = len(SECTORS)
    sa_last = 5 + ns
    C = "CompanyModel"
    sec_rng = "Drivers!$A$6:$A$%d" % sa_last

    cv = wb.active; cv.title = "Cover"
    cv.column_dimensions["A"].width = 34; cv.column_dimensions["B"].width = 100
    cv["A1"] = "Annual Bottom-Up Five-Year Sector Model"; cv["A1"].font = F_TITLE; cv["A1"].fill = NAVY
    cv["A2"] = EXNOTE; cv["A2"].font = F_EX
    rows = [
        ("Purpose", "Estimate a five-year expected annual return (IRR) for each company from earnings power in year 5, a justified exit multiple and dividends; roll companies up by sector; rank sectors and companies; aggregate to a bottom-up market expected return."),
        ("Inspiration", "Public descriptions by David Giroux (T. Rowe Price Capital Appreciation) of his team's annual bottom-up review of every company in the market, looking out five years. Independent teaching template; not his proprietary model."),
        ("Key sources", "WealthTrack, May 15, 2026 (05:40); WealthTrack, Dec 13, 2024 (North Star five-year IRR); Excess Returns, Jun 7, 2025 (120 modeled companies; utilities, energy, real estate together; 40th-percentile build; June/July update)."),
        ("Valuation date (as-of, example)", dt.date(2026, 12, 31)),
        ("Base fiscal year", BASE_YEAR),
        ("Horizon (years)", YEARS),
        ("Terminal fiscal year", BASE_YEAR + YEARS),
        ("Color key", "Blue = input. Black = formula. Green = cross-sheet link. Yellow fill = assumption to review."),
        ("Core math", "Year-5 price = year-5 EPS x exit P/E. Expected IRR = XIRR of [-price today, DPS yr1..yr4, DPS yr5 + year-5 price]. Decomposition: EPS growth + starting dividend yield + annualized multiple change (approximation)."),
        ("Tabs", "Cover, Sources, Drivers, CompanyModel, SectorRollup, Ranking, Scenarios, MarketAggregate, CashFlows, Checks"),
        ("Version", "1.0.0, Dec 31, 2026 (investor-skills v3.1.0; BASELINE_STANDARD v1.0)"),
        ("Disclaimer", "Research template only. Not investment advice; no buy, sell, hold, sizing or price-target recommendation."),
    ]
    for i, (k, v) in enumerate(rows, 4):
        cv.cell(row=i, column=1, value=k).font = F_BOLD
        c = cv.cell(row=i, column=2, value=v); c.font = F_TXT; c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.defined_names["HorizonYears"] = DefinedName("HorizonYears", attr_text="Cover!$B$9")

    sa = wb.create_sheet("Drivers")
    title(sa, "Drivers: sector assumptions, scenario deltas and guardrails")
    sa["A4"] = UNITS; sa["A4"].font = F_NOTE
    sa["A3"] = "One row per sector. Scenario deltas shift EPS growth (percentage points) and exit multiple (turns) in bear and bull cases."; sa["A3"].font = F_NOTE
    hdr(sa, 5, ["Sector", "Treatment", "Bear: EPS growth delta", "Bull: EPS growth delta", "Bear: exit multiple delta (x)", "Bull: exit multiple delta (x)", "Note"], [26, 20, 14, 14, 14, 14, 70])
    for i, s in enumerate(SECTORS):
        r = 6 + i
        for j, v in enumerate(s, 1):
            c = sa.cell(row=r, column=j, value=v)
            c.font = F_IN if j in (2, 3, 4, 5, 6) else F_TXT
            if j in (2, 3, 4, 5, 6): c.fill = INFILL
            if j in (3, 4): c.number_format = PCT
            if j in (5, 6): c.number_format = '0.0'
    fr = sa_last + 2
    sa.cell(row=fr, column=1, value="Guardrails (named inputs used by scenario formulas)").font = F_BOLD
    sa.cell(row=fr + 1, column=1, value="Minimum exit P/E (x)").font = F_TXT
    c = sa.cell(row=fr + 1, column=3, value=1.0); c.font = F_IN; c.fill = INFILL; c.number_format = MULT
    sa.cell(row=fr + 2, column=1, value="Minimum growth rate (floor, keeps 1 + g > 0)").font = F_TXT
    c = sa.cell(row=fr + 2, column=3, value=-0.99); c.font = F_IN; c.fill = INFILL; c.number_format = PCT
    wb.defined_names["MIN_EXIT_PE"] = DefinedName("MIN_EXIT_PE", attr_text="Drivers!$C$%d" % (fr + 1))
    wb.defined_names["MIN_GROWTH"] = DefinedName("MIN_GROWTH", attr_text="Drivers!$C$%d" % (fr + 2))
    sr0 = fr + 4
    sa.cell(row=sr0, column=1, value="Selected case (1 = Bear, 2 = Base, 3 = Bull)").font = F_BOLD
    c = sa.cell(row=sr0, column=3, value=2); c.font = F_IN; c.fill = INFILL
    sa.cell(row=sr0 + 1, column=1, value="Selected case name").font = F_TXT
    sa.cell(row=sr0 + 1, column=3, value='=CHOOSE(CASE_SELECTOR,"Bear","Base","Bull")').font = F_CALC
    sa.cell(row=sr0 + 2, column=1, value="Selected-case weight-averaged expected 5y IRR").font = F_TXT
    c = sa.cell(row=sr0 + 2, column=3, value="=CHOOSE(CASE_SELECTOR,SUMPRODUCT(CompanyModel!$N$@@a@@:$N$@@b@@,Scenarios!$H$@@a@@:$H$@@b@@)/SUM(CompanyModel!$N$@@a@@:$N$@@b@@),MARKET_EXPECTED_IRR,SUMPRODUCT(CompanyModel!$N$@@a@@:$N$@@b@@,Scenarios!$N$@@a@@:$N$@@b@@)/SUM(CompanyModel!$N$@@a@@:$N$@@b@@))".replace("@@a@@", str(first)).replace("@@b@@", str(last))); c.font = F_LINK; c.number_format = PCT
    wb.defined_names["CASE_SELECTOR"] = DefinedName("CASE_SELECTOR", attr_text="Drivers!$C$%d" % sr0)
    wb.defined_names["SELECTED_CASE_IRR"] = DefinedName("SELECTED_CASE_IRR", attr_text="Drivers!$C$%d" % (sr0 + 2))

    cm = wb.create_sheet("CompanyModel")
    title(cm, "Per-company five-year model (base case)")
    cm["A3"] = "Inputs in blue come from SEC XBRL (historical) or analyst judgment (forecast). Every input has a Sources row with period and as-of date."; cm["A3"].font = F_NOTE
    cm["A4"] = UNITS; cm["A4"].font = F_NOTE
    cols = ["Ticker", "Company", "Sector", "Price", "Price as-of", "GAAP diluted EPS, latest FY", "DPS, latest FY", "FCF per share, latest FY",
            "EPS CAGR to Y5 (assumption)", "Exit P/E at Y5 (assumption)", "DPS CAGR (assumption)", "FCF/share CAGR (assumption)", "Exit P/FCF at Y5 (assumption)", "Index weight % (for market aggregate)",
            "Current P/E", "Current dividend yield", "EPS Y5", "Exit price Y5 (P/E)", "FCF/share Y5", "Exit price Y5 (P/FCF)",
            "DPS Y1", "DPS Y2", "DPS Y3", "DPS Y4", "DPS Y5", "Cumulative DPS",
            "Expected 5y IRR (P/E basis)", "Expected 5y IRR (FCF basis)", "EPS growth (ann.)", "Dividend yield (start)", "Multiple change (ann.)", "Approx. return (sum)", "Treatment", "Quality / fatal-flaw note"]
    widths = [9, 20, 20, 9, 18, 12, 10, 11, 11, 11, 10, 11, 11, 11, 9, 10, 9, 10, 10, 11, 8, 8, 8, 8, 8, 10, 12, 12, 10, 10, 10, 10, 18, 34]
    hdr(cm, 5, cols, widths)
    src_rows = []
    for i, cdat in enumerate(COMPANIES):
        r = first + i
        (tk, nm, sec, px, eps, dps, fcf, g, xpe, dg, fg, xpf, wt, note) = cdat
        vals = {1: tk, 2: nm, 3: sec, 4: px, 6: eps, 7: dps, 8: fcf, 9: g, 10: xpe, 11: dg, 12: fg, 13: xpf, 14: wt, 34: note}
        for j, v in vals.items():
            c = cm.cell(row=r, column=j, value=v); c.font = F_IN
            if j in (9, 10, 11, 12, 13): c.fill = INFILL
        c = cm.cell(row=r, column=5, value="=Cover!$B$7"); c.font = F_LINK; c.number_format = "yyyy-mm-dd"
        for j in (4, 6, 7, 8): cm.cell(row=r, column=j).number_format = NUM
        for j in (9, 11, 12): cm.cell(row=r, column=j).number_format = PCT
        cm.cell(row=r, column=14).number_format = '0.00'
        for j in (10, 13): cm.cell(row=r, column=j).number_format = MULT
        f = {
            15: '=IF(F{r}>0,D{r}/F{r},"")'.format(r=r),
            16: '=G{r}/D{r}'.format(r=r),
            17: '=F{r}*(1+I{r})^HorizonYears'.format(r=r),
            18: '=Q{r}*J{r}'.format(r=r),
            19: '=IF(H{r}>0,H{r}*(1+L{r})^HorizonYears,"")'.format(r=r),
            20: '=IF(AND(H{r}>0,M{r}>0),S{r}*M{r},"")'.format(r=r),
            21: '=G{r}*(1+K{r})'.format(r=r),
            22: '=U{r}*(1+K{r})'.format(r=r),
            23: '=V{r}*(1+K{r})'.format(r=r),
            24: '=W{r}*(1+K{r})'.format(r=r),
            25: '=X{r}*(1+K{r})'.format(r=r),
            26: '=SUM(U{r}:Y{r})'.format(r=r),
            27: '=XIRR(CF_E_{r},CF_D)'.format(r=r),
            28: '=IF(T{r}="","",XIRR(CF_F_{r},CF_D))'.format(r=r),
            29: '=(Q{r}/F{r})^(1/HorizonYears)-1'.format(r=r),
            30: '=P{r}'.format(r=r),
            31: '=(J{r}/O{r})^(1/HorizonYears)-1'.format(r=r),
            32: '=AC{r}+AD{r}+AE{r}'.format(r=r),
            33: '=IFERROR(INDEX(Drivers!$B$6:$B$@@sl@@,MATCH(C{r},@@sr@@,0)),"")'.format(r=r).replace("@@sl@@", str(sa_last)).replace("@@sr@@", sec_rng),
        }
        for j, fx in f.items():
            c = cm.cell(row=r, column=j, value=fx)
            c.font = F_LINK if j in (27, 28, 33) else F_CALC
        cm.cell(row=r, column=15).number_format = MULT
        for j in (18, 20): cm.cell(row=r, column=j).number_format = PX
        for j in (17, 19, 21, 22, 23, 24, 25, 26): cm.cell(row=r, column=j).number_format = NUM
        for j in (16, 27, 28, 29, 30, 31, 32): cm.cell(row=r, column=j).number_format = PCT
        for j in (4, 6, 7, 8, 9, 10, 11, 12, 13, 14):
            cm.cell(row=r, column=j).comment = Comment("EXAMPLE placeholder input. Replace with a verified value and cite it on Sources (Source | form/accession | XBRL tag | period | as-of | URL).", "investor-skills")
        for j, fld, per in ((4, "Price", "close on valuation date"), (6, "GAAP diluted EPS", "FY2026"), (7, "DPS", "FY2026"), (8, "FCF per share", "FY2026")):
            src_rows.append((tk, fld, cm.cell(row=r, column=j).value, per, "2026-12-31", "EXAMPLE placeholder (no filing)", "", "", ""))
        for j, fld in ((9, "EPS CAGR assumption"), (10, "Exit P/E assumption"), (11, "DPS CAGR assumption"), (12, "FCF/share CAGR assumption"), (13, "Exit P/FCF assumption")):
            src_rows.append((tk, fld, cm.cell(row=r, column=j).value, "forecast FY2027-FY2031", "2026-12-31", "EXAMPLE analyst assumption", "", "", ""))
    cm.cell(row=5, column=35, value="Rank key (IRR + row tie-break)").font = F_HDR
    for i in range(n):
        r = first + i
        c = cm.cell(row=r, column=35, value="=AA{r}-(ROW()-{f})/1000000000".format(r=r, f=first)); c.font = F_CALC; c.number_format = "0.000000%"
    cm.column_dimensions["AI"].hidden = True
    cm.freeze_panes = "D6"

    cf = wb.create_sheet("CashFlows")
    title(cf, "Cash-flow schedule for XIRR (all formulas)")
    cf["A3"] = "Year 0 outflow is the price; years 1-4 receive DPS; year 5 receives DPS plus the exit price. " + UNITS; cf["A3"].font = F_NOTE
    cf["A4"] = "Date"; cf["A4"].font = F_HDR
    for k in range(YEARS + 1):
        c = cf.cell(row=4, column=2 + k, value='=EDATE(Cover!$B$7,12*{k})'.format(k=k))
        c.number_format = "yyyy-mm-dd"; c.font = F_LINK
    wb.defined_names["CF_D"] = DefinedName("CF_D", attr_text="CashFlows!$B$4:$G$4")
    cf["A5"] = "Series"; cf["A5"].font = F_HDR
    r = 6
    for i in range(n):
        cr = first + i
        cf.cell(row=r, column=1, value='=CompanyModel!A{cr}&" P/E"'.format(cr=cr)).font = F_LINK
        cf.cell(row=r, column=2, value="=-CompanyModel!D{cr}".format(cr=cr))
        for k, col in enumerate(["U", "V", "W", "X"]):
            cf.cell(row=r, column=3 + k, value="=CompanyModel!{col}{cr}".format(col=col, cr=cr))
        cf.cell(row=r, column=7, value="=CompanyModel!Y{cr}+CompanyModel!R{cr}".format(cr=cr))
        wb.defined_names["CF_E_{cr}".format(cr=cr)] = DefinedName("CF_E_{cr}".format(cr=cr), attr_text="CashFlows!$B$%d:$G$%d" % (r, r))
        r += 1
        cf.cell(row=r, column=1, value='=CompanyModel!A{cr}&" FCF"'.format(cr=cr)).font = F_LINK
        cf.cell(row=r, column=2, value="=-CompanyModel!D{cr}".format(cr=cr))
        for k, col in enumerate(["U", "V", "W", "X"]):
            cf.cell(row=r, column=3 + k, value="=CompanyModel!{col}{cr}".format(col=col, cr=cr))
        cf.cell(row=r, column=7, value='=IF(CompanyModel!T{cr}="","",CompanyModel!Y{cr}+CompanyModel!T{cr})'.format(cr=cr))
        wb.defined_names["CF_F_{cr}".format(cr=cr)] = DefinedName("CF_F_{cr}".format(cr=cr), attr_text="CashFlows!$B$%d:$G$%d" % (r, r))
        r += 1
    for rr in range(6, r):
        for cc in range(2, 8):
            cf.cell(row=rr, column=cc).number_format = PX
            cf.cell(row=rr, column=cc).font = F_LINK
    cf.column_dimensions["A"].width = 18

    sr = wb.create_sheet("SectorRollup")
    title(sr, "Sector roll-up (base case)")
    sr["A3"] = "Median and weight-averaged expected five-year IRR by sector, with current and exit multiples. " + UNITS; sr["A3"].font = F_NOTE
    hdr(sr, 5, ["Sector", "Treatment", "Companies", "Median expected 5y IRR", "Weight-avg expected 5y IRR", "Median current P/E", "Median exit P/E", "Median dividend yield", "Sector rank (by median IRR)", "Top company in sector", "Top company IRR"],
        [24, 20, 11, 14, 14, 12, 12, 12, 12, 20, 12])
    sr_last = 5 + ns
    rng_sec = "{C}!$C$@@a@@:$C$@@b@@".format(C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last))
    for i in range(ns):
        r = 6 + i
        sr.cell(row=r, column=1, value="=Drivers!A{r}".format(r=r))
        sr.cell(row=r, column=2, value="=Drivers!B{r}".format(r=r))
        sr.cell(row=r, column=3, value='=COUNTIF({s},A{r})'.format(s=rng_sec, r=r))
        sr.cell(row=r, column=4, value='=MEDIAN(IF({s}=A{r},{C}!$AA$@@a@@:$AA$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=5, value='=SUMPRODUCT(({s}=A{r})*({C}!$N$@@a@@:$N$@@b@@)*({C}!$AA$@@a@@:$AA$@@b@@))/SUMPRODUCT(({s}=A{r})*({C}!$N$@@a@@:$N$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=6, value='=MEDIAN(IF({s}=A{r},{C}!$O$@@a@@:$O$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=7, value='=MEDIAN(IF({s}=A{r},{C}!$J$@@a@@:$J$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=8, value='=MEDIAN(IF({s}=A{r},{C}!$P$@@a@@:$P$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=9, value='=RANK(D{r},$D$6:$D$@@l@@,0)'.format(r=r).replace("@@l@@", str(sr_last)))
        sr.cell(row=r, column=11, value='=MAX(IF({s}=A{r},{C}!$AA$@@a@@:$AA$@@b@@))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        sr.cell(row=r, column=10, value='=INDEX({C}!$B$@@a@@:$B$@@b@@,MATCH(1,INDEX(({s}=A{r})*({C}!$AA$@@a@@:$AA$@@b@@=K{r}),0),0))'.format(s=rng_sec, r=r, C=C).replace("@@a@@", str(first)).replace("@@b@@", str(last)))
        for col in (4, 6, 7, 8, 10, 11):
            c = sr.cell(row=r, column=col)
            c.value = ArrayFormula(c.coordinate, c.value)
        for j in range(1, 12):
            sr.cell(row=r, column=j).font = F_LINK
        for j in (4, 5, 8, 11): sr.cell(row=r, column=j).number_format = PCT
        for j in (6, 7): sr.cell(row=r, column=j).number_format = MULT
    chart = BarChart(); chart.title = "Median expected 5y IRR by sector (EXAMPLE)"; chart.y_axis.numFmt = "0%"
    chart.add_data(Reference(sr, min_col=4, min_row=5, max_row=sr_last), titles_from_data=True)
    chart.set_categories(Reference(sr, min_col=1, min_row=6, max_row=sr_last)); chart.legend = None
    chart.height = 8; chart.width = 18
    sr.add_chart(chart, "A{r}".format(r=sr_last + 3))

    sc = wb.create_sheet("Scenarios")
    title(sc, "Scenarios: bear / base / bull")
    sc["A3"] = "Bear and bull apply the sector deltas from Drivers to EPS growth and exit P/E. Dividend growth shifts with EPS growth. " + UNITS; sc["A3"].font = F_NOTE
    hdr(sc, 5, ["Ticker", "Sector", "Bear EPS CAGR", "Bear exit P/E", "Bear EPS Y5", "Bear exit price", "Bear cumulative DPS", "Bear IRR",
                "Base IRR", "Bull EPS CAGR", "Bull exit P/E", "Bull EPS Y5", "Bull exit price", "Bull IRR", "Bull cumulative DPS"],
        [9, 22, 10, 10, 10, 10, 11, 10, 10, 10, 10, 10, 10, 10, 11])
    sc.cell(row=4, column=17, value="Bear cash flows (Y0..Y5)").font = F_NOTE
    sc.cell(row=4, column=24, value="Bull cash flows (Y0..Y5)").font = F_NOTE
    for i in range(n):
        r = first + i
        sc.cell(row=r, column=1, value="={C}!A{r}".format(C=C, r=r)).font = F_LINK
        sc.cell(row=r, column=2, value="={C}!C{r}".format(C=C, r=r)).font = F_LINK
        def m(col, r=r):
            return 'INDEX(Drivers!$%s$6:$%s$%d,MATCH(B%d,%s,0))' % (col, col, sa_last, r, sec_rng)
        sc.cell(row=r, column=3, value='={C}!I{r}+{m}'.format(C=C, r=r, m=m("C")))
        sc.cell(row=r, column=4, value='=MAX(MIN_EXIT_PE,{C}!J{r}+{m})'.format(C=C, r=r, m=m("E")))
        sc.cell(row=r, column=5, value='={C}!F{r}*(1+C{r})^HorizonYears'.format(C=C, r=r))
        sc.cell(row=r, column=6, value='=E{r}*D{r}'.format(r=r))
        sc.cell(row=r, column=7, value='=SUMPRODUCT({C}!G{r}*(1+MAX(MIN_GROWTH,{C}!K{r}+{m}))^ROW($1:$5))'.format(C=C, r=r, m=m("C")))
        sc.cell(row=r, column=9, value='={C}!AA{r}'.format(C=C, r=r))
        sc.cell(row=r, column=10, value='={C}!I{r}+{m}'.format(C=C, r=r, m=m("D")))
        sc.cell(row=r, column=11, value='=MAX(MIN_EXIT_PE,{C}!J{r}+{m})'.format(C=C, r=r, m=m("F")))
        sc.cell(row=r, column=12, value='={C}!F{r}*(1+J{r})^HorizonYears'.format(C=C, r=r))
        sc.cell(row=r, column=13, value='=L{r}*K{r}'.format(r=r))
        sc.cell(row=r, column=15, value='=SUMPRODUCT({C}!G{r}*(1+MAX(MIN_GROWTH,{C}!K{r}+{m}))^ROW($1:$5))'.format(C=C, r=r, m=m("D")))
        for base_col, pxcol, dcol, tgt in ((17, "F", "C", 8), (24, "M", "D", 14)):
            sc.cell(row=r, column=base_col, value='=-{C}!D{r}'.format(C=C, r=r))
            for k in range(1, YEARS + 1):
                dps = '{C}!G{r}*(1+MAX(MIN_GROWTH,{C}!K{r}+{m}))^{k}'.format(C=C, r=r, m=m(dcol), k=k)
                sc.cell(row=r, column=base_col + k, value=('={d}+{p}{r}'.format(d=dps, p=pxcol, r=r) if k == YEARS else '=' + dps))
            L1 = get_column_letter(base_col); L2 = get_column_letter(base_col + YEARS)
            sc.cell(row=r, column=tgt, value='=XIRR({a}{r}:{b}{r},CF_D)'.format(a=L1, b=L2, r=r))
        for j in range(3, 30):
            if sc.cell(row=r, column=j).value is not None:
                sc.cell(row=r, column=j).font = F_CALC
        for j in (3, 8, 9, 10, 14): sc.cell(row=r, column=j).number_format = PCT
        for j in (7, 15): sc.cell(row=r, column=j).number_format = NUM
        for j in (4, 11): sc.cell(row=r, column=j).number_format = MULT
        for j in (5, 6, 12, 13): sc.cell(row=r, column=j).number_format = NUM

    rk = wb.create_sheet("Ranking")
    title(rk, "Expected-return ranking (research output, not advice)")
    rk["A3"] = "Companies ordered by base-case expected five-year IRR using formulas. Rank 1 = highest expected IRR. " + UNITS; rk["A3"].font = F_NOTE
    hdr(rk, 5, ["Rank", "Ticker", "Company", "Sector", "Expected 5y IRR (P/E)", "Expected 5y IRR (FCF)", "Bear IRR", "Bull IRR", "Current P/E", "Exit P/E", "Spread bull-bear"], [7, 9, 22, 22, 12, 12, 10, 10, 9, 9, 11])
    for i in range(n):
        r = 6 + i
        rk.cell(row=r, column=1, value=i + 1).font = F_TXT
        pos = 'MATCH(LARGE({C}!$AI$@@a@@:$AI$@@b@@,A{r}),{C}!$AI$@@a@@:$AI$@@b@@,0)'.format(C=C, r=r).replace("@@a@@", str(first)).replace("@@b@@", str(last))
        for j, col in ((2, "A"), (3, "B"), (4, "C"), (5, "AA"), (6, "AB"), (9, "O"), (10, "J")):
            rk.cell(row=r, column=j, value='=INDEX({C}!$@c@$@@a@@:$@c@$@@b@@,{p})'.format(C=C, p=pos).replace("@c@", col).replace("@@a@@", str(first)).replace("@@b@@", str(last))).font = F_LINK
        rk.cell(row=r, column=7, value='=INDEX(Scenarios!$H$@@a@@:$H$@@b@@,{p})'.format(p=pos).replace("@@a@@", str(first)).replace("@@b@@", str(last))).font = F_LINK
        rk.cell(row=r, column=8, value='=INDEX(Scenarios!$N$@@a@@:$N$@@b@@,{p})'.format(p=pos).replace("@@a@@", str(first)).replace("@@b@@", str(last))).font = F_LINK
        rk.cell(row=r, column=11, value='=H{r}-G{r}'.format(r=r)).font = F_CALC
        for j in (5, 6, 7, 8, 11): rk.cell(row=r, column=j).number_format = PCT
        for j in (9, 10): rk.cell(row=r, column=j).number_format = MULT

    ma = wb.create_sheet("MarketAggregate")
    title(ma, "Bottom-up market aggregate")
    ma["A3"] = "Weight-averaged company expected returns, with a cross-check from aggregate earnings power and the aggregate exit multiple. " + UNITS; ma["A3"].font = F_NOTE
    R = lambda col: "{C}!$@c@$@@a@@:$@c@$@@b@@".format(C=C).replace("@c@", col).replace("@@a@@", str(first)).replace("@@b@@", str(last))
    labels = [
        ("Companies modeled", "=COUNTA({x})".format(x=R("A")), "0"),
        ("Sum of index weights (%)", "=SUM({x})".format(x=R("N")), "0.00"),
        ("Weight-averaged expected 5y IRR (bottom-up)", "=SUMPRODUCT({w},{i})/SUM({w})".format(w=R("N"), i=R("AA")), PCT),
        ("Median company expected 5y IRR", "=MEDIAN({i})".format(i=R("AA")), PCT),
        ("Weight-averaged current P/E", "=SUM({w})/SUMPRODUCT({w},{e}/{p})".format(w=R("N"), p=R("D"), e=R("F")), MULT),
        ("Weight-averaged exit P/E", "=SUMPRODUCT({w},{x}/{p})/SUMPRODUCT({w},{q}/{p})".format(w=R("N"), x=R("R"), p=R("D"), q=R("Q")), MULT),
        ("Aggregate EPS growth, annualized", "=(SUMPRODUCT({w},{q}/{p})/SUMPRODUCT({w},{f}/{p}))^(1/HorizonYears)-1".format(w=R("N"), q=R("Q"), f=R("F"), p=R("D")), PCT),
        ("Aggregate starting dividend yield", "=SUMPRODUCT({w},{d}/{p})/SUM({w})".format(w=R("N"), d=R("G"), p=R("D")), PCT),
        ("Aggregate multiple change, annualized", "=(B10/B9)^(1/HorizonYears)-1", PCT),
        ("Cross-check (growth + yield + multiple change)", "=B11+B12+B13", PCT),
        ("Best sector (median IRR)", "=INDEX(SectorRollup!A6:A@@l@@,MATCH(1,SectorRollup!I6:I@@l@@,0))".replace("@@l@@", str(sr_last)), None),
        ("Weakest sector (median IRR)", "=INDEX(SectorRollup!A6:A@@l@@,MATCH(MIN(SectorRollup!D6:D@@l@@),SectorRollup!D6:D@@l@@,0))".replace("@@l@@", str(sr_last)), None),
    ]
    ma.column_dimensions["A"].width = 58; ma.column_dimensions["B"].width = 22
    for i, (lab, fx, fmt) in enumerate(labels, 5):
        ma.cell(row=i, column=1, value=lab).font = F_BOLD
        c = ma.cell(row=i, column=2, value=fx); c.font = F_LINK
        if fmt: c.number_format = fmt
    ma["A18"] = "Weights are EXAMPLE index weights. With the full S&P 500 the aggregate approximates the bottom-up market expected return Giroux describes."
    ma["A18"].font = F_NOTE

    so = wb.create_sheet("Sources")
    title(so, "Sources ledger")
    so["A3"] = "One row per input: value, period, as-of date, source, form, XBRL tag, URL. Prototype rows are EXAMPLE placeholders."; so["A3"].font = F_NOTE
    hdr(so, 5, ["Ticker", "Input", "Value", "Period", "As-of date", "Source", "Form / accession", "XBRL tag", "URL"], [9, 24, 14, 20, 12, 30, 22, 30, 40])
    for i, row in enumerate(src_rows):
        for j, v in enumerate(row, 1):
            so.cell(row=6 + i, column=j, value=v).font = F_TXT
    for i, cdat in enumerate(COMPANIES):
        src_rows.append((cdat[0], "Index weight %", cm.cell(row=r, column=14).value, "valuation-date index weight", "2026-12-31", "EXAMPLE placeholder (index provider)", "", "", ""))
    for i, sec in enumerate(SECTORS):
        rr = 6 + i
        for col, fld in ((3, "Bear EPS growth delta"), (4, "Bull EPS growth delta"), (5, "Bear exit multiple delta"), (6, "Bull exit multiple delta")):
            src_rows.append((sec[0], fld, sa.cell(row=rr, column=col).value, "scenario assumption", "2026-12-31", "EXAMPLE analyst assumption", "", "", ""))
    src_rows.append(("Guardrail", "Minimum exit P/E", 1.0, "model guardrail", "2026-12-31", "Template default", "", "", ""))
    src_rows.append(("Guardrail", "Minimum growth rate", -0.99, "model guardrail", "2026-12-31", "Template default", "", "", ""))
    for i, row in enumerate(src_rows):
        for j, v in enumerate(row, 1):
            so.cell(row=6 + i, column=j, value=v).font = F_TXT
    r0 = 6 + len(src_rows) + 1
    so.cell(row=r0, column=1, value="Method sources (public statements by David Giroux)").font = F_BOLD
    meth = [
        ("WealthTrack, May 15, 2026, 05:40", "https://podcasters.spotify.com/pod/show/wealthtrack/episodes/Superstar-Investor-David-Giroux-Finds-Opportunities-in-a-Bifurcated-Market-e3jduml"),
        ("WealthTrack, Dec 13, 2024", "https://www.youtube.com/watch?v=0fja4hu4FeU"),
        ("WealthTrack, Jan 20, 2025 (episode 2129)", "https://www.youtube.com/watch?v=s2jCtdOR_qU"),
        ("WealthTrack, Jun 26, 2026 (episode 2252)", "https://www.youtube.com/watch?v=4SEeCCMn3Gk"),
        ("Excess Returns, Jun 7, 2025", "https://www.youtube.com/watch?v=J6SBVS7VpTA"),
        ("Excess Returns, Feb 7, 2026", "https://www.youtube.com/watch?v=fKh6Oay6CtU"),
    ]
    for k, (a, b) in enumerate(meth, 1):
        so.cell(row=r0 + k, column=1, value=a).font = F_TXT
        so.cell(row=r0 + k, column=6, value=b).font = F_TXT

    ck = wb.create_sheet("Checks")
    title(ck, "Checks")
    ck["A2"] = "All assertions must evaluate to TRUE before delivery. " + UNITS; ck["A2"].font = F_NOTE
    ck["A4"] = "ALL_CHECKS_PASS"; ck["A4"].font = F_BOLD
    checks = [
        ("Every company has a sector listed in Drivers", '=SUMPRODUCT(--(COUNTIF({sr},{s})=0))=0'.format(sr=sec_rng, s=rng_sec), "Unmapped sectors break roll-ups"),
        ("Every company has positive price and EPS", '=AND(MIN({p})>0,MIN({e})>0)'.format(p=R("D"), e=R("F")), ""),
        ("Every base IRR computed", '=COUNT({i})=COUNTA({a})'.format(i=R("AA"), a=R("A")), ""),
        ("Bear IRR <= Base IRR for every company", '=SUMPRODUCT(--(Scenarios!H{a}:H{b}>Scenarios!I{a}:I{b}+0.0000001))=0'.format(a=first, b=last), ""),
        ("Base IRR <= Bull IRR for every company", '=SUMPRODUCT(--(Scenarios!I{a}:I{b}>Scenarios!N{a}:N{b}+0.0000001))=0'.format(a=first, b=last), ""),
        ("Sector company counts sum to company count", '=SUM(SectorRollup!C6:C@@l@@)=COUNTA({a})'.format(a=R("A")).replace("@@l@@", str(sr_last)), ""),
        ("Ranking lists every company once", '=SUMPRODUCT(--(COUNTIF(Ranking!B6:B{b},Ranking!B6:B{b})>1))=0'.format(b=5 + n), ""),
        ("Decomposition within 3 pts of IRR for every company (diagnostic)", '=SUMPRODUCT(--(ABS({x}-{i})>0.03))=0'.format(x=R("AF"), i=R("AA")), "Approximation; growing dividends cause small gaps"),
        ("Every required company input has exactly one Sources row", '=SUMPRODUCT(--(COUNTIFS(Sources!$A$6:$A$400,{C}!$A$@@a@@:$A$@@b@@,Sources!$B$6:$B$400,SourcesReqFields)=1))=ROWS({C}!$A$@@a@@:$A$@@b@@)*COLUMNS(SourcesReqFields)'.replace("@@a@@", str(first)).replace("@@b@@", str(last)).format(C=C), "Checks each ticker x required input pair (10 per company) exactly once"),
    ]
    from openpyxl.workbook.defined_name import DefinedName as _DN
    wb.defined_names["SourcesReqFields"] = _DN("SourcesReqFields", attr_text='{"Price","GAAP diluted EPS","DPS","FCF per share","EPS CAGR assumption","Exit P/E assumption","DPS CAGR assumption","FCF/share CAGR assumption","Exit P/FCF assumption","Index weight %"}')
    checks.append(("Case selector is 1, 2 or 3", "=AND(ISNUMBER(CASE_SELECTOR),CASE_SELECTOR>=1,CASE_SELECTOR<=3,CASE_SELECTOR=INT(CASE_SELECTOR))", "Drivers selected-case control"))
    n_checks = len(checks)
    ck["C4"] = "=AND(C7:C{e})".format(e=6 + n_checks)
    ck["C4"].font = F_BOLD; ck["C4"].fill = GREY
    wb.defined_names["ALL_CHECKS_PASS"] = DefinedName("ALL_CHECKS_PASS", attr_text="Checks!$C$4")
    hdr(ck, 6, ["Check", "Detail", "Pass (TRUE/FALSE)"], [64, 60, 18])
    for i, (lab, fx, det) in enumerate(checks, 7):
        ck.cell(row=i, column=1, value=lab).font = F_TXT
        ck.cell(row=i, column=2, value=det).font = F_NOTE
        ck.cell(row=i, column=3, value=fx).font = F_CALC
    ck.cell(row=8 + n_checks, column=1, value="Checks passing").font = F_BOLD
    ck.cell(row=8 + n_checks, column=3, value='=COUNTIF(C7:C{e},TRUE)&" of {k}"'.format(e=6 + n_checks, k=n_checks)).font = F_BOLD

    order = ["Cover", "Sources", "Drivers", "CompanyModel", "SectorRollup", "Ranking", "Scenarios", "MarketAggregate", "CashFlows", "Checks"]
    wb.defined_names["MARKET_EXPECTED_IRR"] = DefinedName("MARKET_EXPECTED_IRR", attr_text="MarketAggregate!$B$7")
    wb.defined_names["MARKET_MEDIAN_IRR"] = DefinedName("MARKET_MEDIAN_IRR", attr_text="MarketAggregate!$B$8")
    wb.defined_names["BEST_SECTOR"] = DefinedName("BEST_SECTOR", attr_text="MarketAggregate!$B$15")
    wb.defined_names["WEAKEST_SECTOR"] = DefinedName("WEAKEST_SECTOR", attr_text="MarketAggregate!$B$16")
    wb._sheets = [wb[s] for s in order]
    wb.save(path)
    manifest = {
        "workbook": Path(path).name,
        "template": "five-year-sector-model",
        "skill": "annual-five-year-sector-model",
        "standard": "BASELINE_STANDARD v1.0",
        "as_of": "2026-12-31",
        "generated": dt.date.today().isoformat(),
        "example_data": True,
        "sheets": order,
        "companies": n,
        "sectors": ns,
        "named_ranges": sorted(wb.defined_names.keys()),
        "all_checks_pass": None,
        "note": "EXAMPLE data only. Recalculate with headless LibreOffice, confirm Checks!C4 (ALL_CHECKS_PASS) is TRUE, and run audit-a-model before delivery.",
    }
    mp = Path(path).with_suffix(".manifest.json")
    mp.write_text(json.dumps(manifest, indent=2) + "\n")
    print("saved", path)
    print("saved", mp)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build the annual bottom-up five-year sector model workbook (EXAMPLE data) plus a sidecar .manifest.json. Offline; no network.")
    ap.add_argument("--out", "-o", default="five-year-sector-model.xlsx", help="Output .xlsx path (default: five-year-sector-model.xlsx)")
    a = ap.parse_args()
    build(a.out)
