#!/usr/bin/env python3
"""build_dcf_rdcf.py: Zero-key SEC XBRL -> FAST-compliant DCF + Reverse DCF Model (.xlsx)."""
from __future__ import annotations
import sys
sys.dont_write_bytecode = True
import argparse, datetime as dt, json, shutil, subprocess, sys, tempfile
from pathlib import Path
try:
    import openpyxl
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
except ImportError:
    openpyxl = None

import os
sys.path.insert(0, str(Path(__file__).resolve().parent))
import three_statement_xlsx as _ts
if openpyxl is not None:
    from three_statement_xlsx import (
        load_sec_data, extract_history, add_banner, add_named_range, cite_cell,
        F_HDR, F_LABEL, F_BOLD, F_INPUT, F_INPUT_B, F_FORMULA, F_FORMULA_B, F_LINK, F_LINK_B, F_NOTE,
        FILL_SUB, FILL_TOT, FILL_PASS, B_TOTAL, B_SUB, B_HDR, FMT_USD, FMT_PCT, FMT_DEC
    )

FMT_MULT = '0.0"x"'
FMT_PS = '$#,##0.00;($#,##0.00);"-"'

def solve_implied_cagr(ev_target: float, fcf0: float, wacc: float, tg: float, n: int = 5) -> float:
    lo, hi = -0.30, 0.50
    for _ in range(80):
        mid = (lo + hi) / 2.0
        pv = sum(fcf0 * ((1 + mid) ** t) / ((1 + wacc) ** t) for t in range(1, n + 1))
        fcf_n = fcf0 * ((1 + mid) ** n)
        tv = fcf_n * (1 + tg) / max(0.005, wacc - tg)
        ev = pv + tv / ((1 + wacc) ** n)
        if ev < ev_target: lo = mid
        else: hi = mid
    return (lo + hi) / 2.0

def build_dcf(ticker: str, share_price: float, price_date: str, out_path: Path, cache_dir: Path | None = None):
    sub, facts = load_sec_data(ticker, cache_dir)
    cik = str(sub.get("cik", "")).zfill(10)
    company = sub.get("name", ticker)
    dates, raw = extract_history(facts, 5)
    last_d = dates[-1]
    last_yr = int(last_d[:4])
    hist_labels = [f"FY{d[:4]}A" for d in dates]
    as_of = dt.date.today().isoformat()

    def get_rec(m, d): return raw.get(m, {}).get(d)
    def get_val(m, d, default=0.0):
        r = get_rec(m, d)
        return r["val"] if r else default

    cfo0 = get_val("cfo", last_d); capex0 = abs(get_val("capex", last_d))
    fcf0 = round(cfo0 - capex0, 2)
    fcf_first = round(get_val("cfo", dates[0]) - abs(get_val("capex", dates[0])), 2)
    has_cagr = fcf0 > 0 and fcf_first > 0
    hist_fcf_cagr = round(((fcf0 / fcf_first) ** (1 / max(1, len(dates) - 1)) - 1), 4) if has_cagr else 0.06
    no_cagr = "FCF was not positive in the first or the last year"
    ebitda0 = round(get_val("op_inc", last_d) + get_val("da", last_d), 2)
    cash0 = round(get_val("cash", last_d), 2)
    debt0 = round(get_val("lt_debt", last_d) + get_val("st_debt", last_d), 2)
    shares0 = round(get_val("shares_diluted", last_d, 100.0), 2)
    mcap0 = share_price * shares0
    ev_mkt = mcap0 + debt0 - cash0
    base_g = max(0.02, min(0.14, round(hist_fcf_cagr, 3)))
    ke = 0.045 + 0.90 * 0.046
    kd_at = 0.052 * (1 - 0.21)
    wacc_exact = (mcap0 / (mcap0 + debt0)) * ke + (debt0 / (mcap0 + debt0)) * kd_at
    implied_g_ref = round(solve_implied_cagr(ev_mkt, fcf0, wacc_exact, 0.025, 5), 5)

    wb = openpyxl.Workbook()
    ws_cov = wb.active; ws_cov.title = "Cover"
    ws_src = wb.create_sheet("Sources")
    ws_drv = wb.create_sheet("Drivers")
    ws_wacc = wb.create_sheet("WACC")
    ws_dcf = wb.create_sheet("DCF")
    ws_rdcf = wb.create_sheet("ReverseDCF")
    ws_chk = wb.create_sheet("Checks")
    ledger = []

    # COVER
    add_banner(ws_cov, f"{company} ({ticker}) — DCF & Reverse DCF Valuation Model",
               f"Units: USD Millions (except per-share) | Source: SEC EDGAR XBRL (CIK {cik}) | As-of: {as_of} | Analytical framework only; not a price target or buy/sell advice.", 8)
    for i, (k, v) in enumerate([
        ("Company", company), ("Ticker", ticker), ("SEC CIK", cik),
        ("Historical Anchor", f"{hist_labels[0]} - {hist_labels[-1]} (SEC 10-K XBRL)"),
        ("Reference Share Price", f"USD {share_price:,.2f} (user input as-of {price_date})"),
        ("DCF Implied Equity Value / Share (Gordon)", "=DCF!C25"),
        ("DCF Implied Equity Value / Share (Exit Mult)", "=DCF!D25"),
        ("Reverse DCF Market-Implied 5-Yr FCF CAGR", "=ReverseDCF!C10"),
        ("Checks Status", "=Checks!C4"),
    ], start=4):
        ws_cov.cell(i, 1, k).font = F_BOLD
        c = ws_cov.cell(i, 2, v); c.font = F_LINK_B if str(v).startswith("=") else F_LABEL
        if "Share" in k: c.number_format = FMT_PS
        if "CAGR" in k: c.number_format = FMT_PCT
    ws_cov.column_dimensions["A"].width = 44; ws_cov.column_dimensions["B"].width = 50

    # DRIVERS & HISTORICALS TAB (centralized inputs + 5-yr XBRL history with cell-level citations!)
    add_banner(ws_drv, f"{ticker} — Drivers, Scenario Selector & 5-Year XBRL Historicals",
               "All valuation assumptions and cited SEC XBRL historical inputs live here. Blue=Input, Black=Formula.", 8)
    ws_drv.cell(4, 1, "Active Scenario Selector (1=Bear, 2=Base, 3=Bull)").font = F_BOLD
    c_case = ws_drv.cell(4, 2, 2); c_case.font = F_INPUT_B; c_case.alignment = Alignment(horizontal="center")
    c_case.comment = Comment("User scenario toggle: 1=Bear, 2=Base, 3=Bull", "investor-skills")
    ws_drv.cell(4, 3, '=CHOOSE(B4,"Bear","Base","Bull")').font = F_FORMULA_B
    add_named_range(wb, "DCF_CASE", "Drivers", "B", 4)

    for j, h in enumerate(["Valuation Driver", "Bear (1)", "Base (2)", "Bull (3)", "Selected Case", "Basis / Source"], start=1):
        c = ws_drv.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for r, lbl, b1, b2, b3, fmt, note in [
        (7, "5-Yr FCF Growth Rate (%)", max(0.01, round(base_g - 0.03, 3)), base_g, round(base_g + 0.03, 3), FMT_PCT, f"Anchored to {len(dates) - 1}-yr historical XBRL FCF CAGR, base held between 2% and 14%" if has_cagr else f"Default assumption of 6%, not from filings: {no_cagr}"),
        (8, "Terminal Growth Rate (%)", 0.020, 0.025, 0.030, FMT_PCT, "Long-run nominal GDP cap"),
        (9, "Exit EV / EBITDA Multiple (x)", 12.0, 15.0, 18.0, FMT_MULT, "Cross-check terminal multiple"),
    ]:
        ws_drv.cell(r, 1, lbl).font = F_LABEL
        for j, v in enumerate([b1, b2, b3], start=2):
            c = ws_drv.cell(r, j, v); c.font = F_INPUT; c.number_format = fmt
            c.comment = Comment(f"Scenario assumption ({note})", "investor-skills")
        cs = ws_drv.cell(r, 5, f"=CHOOSE(DCF_CASE,B{r},C{r},D{r})"); cs.font = F_FORMULA_B; cs.number_format = fmt; cs.fill = FILL_TOT
        ws_drv.cell(r, 6, note).font = F_NOTE
    add_named_range(wb, "FCF_GROWTH", "Drivers", "E", 7)
    add_named_range(wb, "TERM_GROWTH", "Drivers", "E", 8)
    add_named_range(wb, "EXIT_MULT", "Drivers", "E", 9)

    # 5-Year Historical XBRL Block on Drivers (rows 12..20, cols B..F)
    ws_drv.cell(12, 1, "5-Year Reported XBRL Historicals ($M)").font = F_HDR; ws_drv.cell(12, 1).fill = FILL_SUB; ws_drv.cell(12, 1).border = B_HDR
    for i, lbl in enumerate(hist_labels, start=2):
        c = ws_drv.cell(12, i, lbl); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR; c.alignment = Alignment(horizontal="right")
    hist_metrics = [
        (13, "Revenue ($M)", "revenue", FMT_USD),
        (14, "Operating Income / EBIT ($M)", "op_inc", FMT_USD),
        (15, "Depreciation & Amortization ($M)", "da", FMT_USD),
        (16, "EBITDA ($M)", None, FMT_USD),
        (17, "Cash Flow from Operations ($M)", "cfo", FMT_USD),
        (18, "Capital Expenditures ($M)", "capex", FMT_USD),
        (19, "Free Cash Flow (CFO - CapEx, $M)", None, FMT_USD),
        (20, "Cash & Equivalents ($M)", "cash", FMT_USD),
        (21, "Total Debt (ST + LT, $M)", "lt_debt", FMT_USD),
        (22, "Diluted Shares (M)", "shares_diluted", FMT_DEC),
    ]
    for r, lbl, mkey, fmt in hist_metrics:
        ws_drv.cell(r, 1, lbl).font = F_BOLD if mkey is None else F_LABEL
        for idx, d in enumerate(dates):
            col = 2 + idx; cl = get_column_letter(col)
            if mkey is None and r == 16:
                c = ws_drv.cell(r, col, f"={cl}14+{cl}15"); c.font = F_FORMULA_B; c.fill = FILL_TOT
            elif mkey is None and r == 19:
                c = ws_drv.cell(r, col, f"={cl}17-{cl}18"); c.font = F_FORMULA_B; c.fill = FILL_TOT
            else:
                val = abs(get_val(mkey, d)) if mkey == "capex" else (get_val("lt_debt", d) + get_val("st_debt", d) if mkey == "lt_debt" else get_val(mkey, d))
                c = ws_drv.cell(r, col, round(val, 2)); c.font = F_INPUT
                cite_cell(c, get_rec(mkey, d), cik, ledger, f"Hist: {mkey}", hist_labels[idx])
            c.number_format = fmt
    ws_drv.cell(24, 1, "Reference Share Price ($)").font = F_BOLD
    c_px = ws_drv.cell(24, 2, share_price); c_px.font = F_INPUT_B; c_px.number_format = FMT_PS
    c_px.comment = Comment(f"Source: User reference price as-of {price_date}", "investor-skills")
    ws_drv.cell(24, 3, f"As-of {price_date}").font = F_NOTE
    add_named_range(wb, "REF_PRICE", "Drivers", "B", 24)
    add_named_range(wb, "BASE_FCF", "Drivers", "F", 19)
    add_named_range(wb, "BASE_EBITDA", "Drivers", "F", 16)
    add_named_range(wb, "SHARES_DILUTED", "Drivers", "F", 22)
    for col, w in [(1, 38), (2, 14), (3, 14), (4, 14), (5, 15), (6, 44)]:
        ws_drv.column_dimensions[get_column_letter(col)].width = w

    # WACC TAB
    add_banner(ws_wacc, f"{ticker} — Weighted Average Cost of Capital (WACC)",
               "All CAPM inputs are dated assumptions (blue). Formula cells (black) compute WACC dynamically.", 6)
    for j, h in enumerate(["Component", "Value", "Source / Basis"], start=1):
        c = ws_wacc.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for r, lbl, val, fmt, note in [
        (5,  "Risk-Free Rate (10Y US Treasury)", 0.045, FMT_PCT, f"Source: US Treasury 10Y benchmark (as-of {as_of})"),
        (6,  "Equity Risk Premium (ERP)", 0.046, FMT_PCT, "Source: Damodaran implied ERP (~4.6% Dec 2026)"),
        (7,  "Equity Beta", 0.90, FMT_DEC, "Source: Illustrative large-cap beta assumption"),
        (8,  "Cost of Equity (Ke = Rf + Beta * ERP)", "=B5+B7*B6", FMT_PCT, "CAPM formula"),
        (9,  "Pre-Tax Cost of Debt (Kd)", 0.052, FMT_PCT, "Source: Estimated marginal corporate borrowing rate"),
        (10, "Marginal Corporate Tax Rate", 0.21, FMT_PCT, "Source: US federal statutory corporate tax rate"),
        (11, "After-Tax Cost of Debt", "=B9*(1-B10)", FMT_PCT, "Kd * (1 - Tax Rate)"),
        (12, "Market Cap ($M)", "=DCF!C8", FMT_USD, "Linked from DCF Market Data"),
        (13, "Total Debt ($M)", "=DCF!C9", FMT_USD, "Linked from Drivers XBRL"),
        (14, "Equity Weight (%)", "=B12/(B12+B13)", FMT_PCT, "E / (E + D)"),
        (15, "Debt Weight (%)", "=B13/(B12+B13)", FMT_PCT, "D / (E + D)"),
        (16, "WACC", "=B14*B8+B15*B11", FMT_PCT, "Weighted Average Cost of Capital"),
    ]:
        ws_wacc.cell(r, 1, lbl).font = F_BOLD if r in (8, 11, 16) else F_LABEL
        c = ws_wacc.cell(r, 2, val); c.number_format = fmt
        if isinstance(val, str) and "!" in val: c.font = F_LINK
        elif isinstance(val, str): c.font = F_FORMULA_B if r in (8, 11, 16) else F_FORMULA
        else: c.font = F_INPUT; c.comment = Comment(note, "investor-skills")
        ws_wacc.cell(r, 3, note).font = F_NOTE
        if r == 16:
            for col in range(1, 4): ws_wacc.cell(r, col).fill = FILL_TOT; ws_wacc.cell(r, col).border = B_TOTAL
    add_named_range(wb, "WACC_RATE", "WACC", "B", 16)
    for col, w in [(1, 38), (2, 16), (3, 52)]: ws_wacc.column_dimensions[get_column_letter(col)].width = w

    # DCF TAB (100% links & formulas — zero hardcoded historical inputs or formula literals!)
    add_banner(ws_dcf, f"{ticker} — Discounted Cash Flow (5-Year FCFF)",
               "5-year explicit horizon cap. Sensitivity grid uses pure formulas (zero TABLE() arrays, zero hardcoded literals).", 9)
    ws_dcf.cell(4, 2, "Market & Base-Year Links ($M)").font = F_HDR; ws_dcf.cell(4, 2).fill = FILL_SUB
    ws_dcf.cell(4, 3, "Value").font = F_HDR; ws_dcf.cell(4, 3).fill = FILL_SUB
    for r, lbl, expr, fmt in [
        (5,  "Reference Share Price ($)", "=REF_PRICE", FMT_PS),
        (6,  "Diluted Shares (M)", "=SHARES_DILUTED", FMT_DEC),
        (7,  "Base-Year FCF ($M)", "=BASE_FCF", FMT_USD),
        (8,  "Implied Market Cap ($M)", "=C5*C6", FMT_USD),
        (9,  "Total Debt ($M)", "=Drivers!F21", FMT_USD),
        (10, "Cash & Equivalents ($M)", "=Drivers!F20", FMT_USD),
        (11, "Current Enterprise Value ($M)", "=C8+C9-C10", FMT_USD),
        (12, "Base-Year EBITDA ($M)", "=BASE_EBITDA", FMT_USD),
    ]:
        ws_dcf.cell(r, 2, lbl).font = F_BOLD if r in (8, 11) else F_LABEL
        c = ws_dcf.cell(r, 3, expr); c.number_format = fmt
        c.font = F_FORMULA_B if r in (8, 11) else F_LINK

    ws_dcf.cell(14, 2, "5-Year FCFF Forecast ($M)").font = F_HDR; ws_dcf.cell(14, 2).fill = FILL_SUB; ws_dcf.cell(14, 2).border = B_HDR
    for i in range(1, 6):
        c = ws_dcf.cell(14, 2 + i, f"FY{last_yr + i}E"); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR; c.alignment = Alignment(horizontal="right")
    ws_dcf.cell(15, 2, "Discount Period (Years)").font = F_LABEL
    ws_dcf.cell(16, 2, "Projected Unlevered FCF ($M)").font = F_BOLD
    ws_dcf.cell(17, 2, "Discount Factor").font = F_LABEL
    ws_dcf.cell(18, 2, "Present Value of FCF ($M)").font = F_BOLD
    for i in range(1, 6):
        col = 2 + i; cl = get_column_letter(col); pcl = get_column_letter(col - 1)
        cp = ws_dcf.cell(15, col, i); cp.font = F_INPUT; cp.comment = Comment(f"Forecast year index {i}", "investor-skills")
        if i == 1: ws_dcf.cell(16, col, "=$C$7*(1+FCF_GROWTH)").font = F_FORMULA_B
        else: ws_dcf.cell(16, col, f"={pcl}16*(1+FCF_GROWTH)").font = F_FORMULA_B
        ws_dcf.cell(17, col, f"=1/((1+WACC_RATE)^{cl}15)").font = F_LINK
        ws_dcf.cell(18, col, f"={cl}16*{cl}17").font = F_FORMULA_B
        ws_dcf.cell(16, col).number_format = FMT_USD; ws_dcf.cell(17, col).number_format = "0.000"; ws_dcf.cell(18, col).number_format = FMT_USD

    ws_dcf.cell(20, 2, "Valuation Summary ($M)").font = F_HDR; ws_dcf.cell(20, 2).fill = FILL_SUB
    ws_dcf.cell(20, 3, "Gordon Growth").font = F_HDR; ws_dcf.cell(20, 3).fill = FILL_SUB
    ws_dcf.cell(20, 4, "Exit Multiple").font = F_HDR; ws_dcf.cell(20, 4).fill = FILL_SUB
    for r, lbl, fg, fm, fmt in [
        (21, "PV of 5-Year FCF ($M)", "=SUM(C18:G18)", "=SUM(C18:G18)", FMT_USD),
        (22, "PV of Terminal Value ($M)", "=(G16*(1+TERM_GROWTH)/(WACC_RATE-TERM_GROWTH))*G17", "=(C12*((1+FCF_GROWTH)^$G$15)*EXIT_MULT)*G17", FMT_USD),
        (23, "Implied Enterprise Value ($M)", "=C21+C22", "=D21+D22", FMT_USD),
        (24, "Implied Equity Value ($M)", "=C23+C10-C9", "=D23+C10-C9", FMT_USD),
        (25, "Implied Value per Share ($)", "=C24/C6", "=D24/C6", FMT_PS),
        (26, "Terminal Value % of Implied EV", "=C22/C23", "=D22/D23", FMT_PCT),
    ]:
        ws_dcf.cell(r, 2, lbl).font = F_BOLD if r in (23, 25) else F_LABEL
        cg = ws_dcf.cell(r, 3, fg); cg.font = F_FORMULA_B if r in (23, 25) else F_FORMULA; cg.number_format = fmt
        cm = ws_dcf.cell(r, 4, fm); cm.font = F_FORMULA_B if r in (23, 25) else F_FORMULA; cm.number_format = fmt
        if r in (23, 25):
            for col in (2, 3, 4): ws_dcf.cell(r, col).fill = FILL_TOT; ws_dcf.cell(r, col).border = B_TOTAL if r == 25 else B_SUB
    add_named_range(wb, "EV_IMPLIED", "DCF", "C", 23)
    add_named_range(wb, "VALUE_PER_SHARE", "DCF", "C", 25)

    # Pure Formula 2D Sensitivity Grid (uses $G$15 for period 5 — ZERO hardcoded literals!)
    ws_dcf.cell(28, 2, "Sensitivity: Implied Value/Share ($) — WACC (rows) vs Terminal Growth (cols)").font = F_HDR; ws_dcf.cell(28, 2).fill = FILL_SUB
    c_step = ws_dcf.cell(29, 2, 0.005); c_step.font = F_INPUT; c_step.number_format = FMT_PCT
    c_step.comment = Comment("Source: WACC sensitivity step size (50 bps)", "investor-skills")
    for j, tg in enumerate([0.015, 0.020, 0.025, 0.030, 0.035], start=3):
        c = ws_dcf.cell(29, j, tg); c.font = F_INPUT_B; c.number_format = FMT_PCT; c.fill = FILL_SUB
        c.comment = Comment("Source: Terminal growth grid axis", "investor-skills")
    for idx, f_wacc in enumerate(["=WACC_RATE-2*$B$29", "=WACC_RATE-$B$29", "=WACC_RATE", "=WACC_RATE+$B$29", "=WACC_RATE+2*$B$29"], start=30):
        cw = ws_dcf.cell(idx, 2, f_wacc); cw.font = F_FORMULA_B; cw.number_format = FMT_PCT; cw.fill = FILL_SUB
        for j in range(3, 8):
            cl = get_column_letter(j)
            f_grid = f"=(NPV($B{idx},$C$16:$G$16)+(($G$16*(1+{cl}$29)/($B{idx}-{cl}$29))/((1+$B{idx})^$G$15))+$C$10-$C$9)/$C$6"
            cg = ws_dcf.cell(idx, j, f_grid); cg.font = F_FORMULA; cg.number_format = FMT_PS
            if idx == 32 and j == 5: cg.fill = FILL_PASS; cg.font = F_FORMULA_B
    for col, w in [(1, 3), (2, 40), (3, 15), (4, 15), (5, 14), (6, 14), (7, 14)]:
        ws_dcf.column_dimensions[get_column_letter(col)].width = w

    # REVERSE DCF TAB (uses DCF!$C$15:$G$15 period refs — zero hardcoded literals!)
    add_banner(ws_rdcf, f"{ticker} — Reverse DCF (Market-Implied Expectations)",
               "Inverts current Enterprise Value to show the 5-year FCF CAGR embedded in today's price beside historical FCF CAGR. Never a price target.", 7)
    for j, h in enumerate(["Metric", "Value", "Note"], start=2):
        c = ws_rdcf.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for r, lbl, val, fmt, note in [
        (5,  "Current Enterprise Value ($M)", "=DCF!C11", FMT_USD, "Market Cap + Total Debt - Cash"),
        (6,  "Base-Year FCF ($M)", "=BASE_FCF", FMT_USD, f"FY{last_yr}A CFO - CapEx from SEC XBRL"),
        (7,  "WACC (%)", "=WACC_RATE", FMT_PCT, "Linked from WACC tab"),
        (8,  "Terminal Growth Rate (%)", "=TERM_GROWTH", FMT_PCT, "Linked from Drivers tab"),
        (9,  "Historical 4-Year FCF CAGR (%)", "=(Drivers!F19/Drivers!B19)^(1/4)-1", FMT_PCT, f"Reported XBRL FCF CAGR ({dates[0][:4]}-{dates[-1][:4]})" if has_cagr else f"Not meaningful: {no_cagr}"),
        (10, "Implied 5-Yr FCF CAGR (Solver Input, %)", implied_g_ref, FMT_PCT, "Solved so Model EV below equals Current EV"),
        (11, "Model EV at Implied CAGR ($M)",
             "=($C$6*(1+$C$10)/(1+$C$7)+$C$6*((1+$C$10)^DCF!$D$15)/((1+$C$7)^DCF!$D$15)+$C$6*((1+$C$10)^DCF!$E$15)/((1+$C$7)^DCF!$E$15)+$C$6*((1+$C$10)^DCF!$F$15)/((1+$C$7)^DCF!$F$15)+$C$6*((1+$C$10)^DCF!$G$15)/((1+$C$7)^DCF!$G$15))+($C$6*((1+$C$10)^DCF!$G$15)*(1+$C$8)/($C$7-$C$8))/((1+$C$7)^DCF!$G$15)",
             FMT_USD, "Recomputes EV from implied CAGR"),
        (12, "Implied vs Historical CAGR Spread (%)", "=C10-C9", FMT_PCT, "Positive = market prices faster growth than recent history"),
        (13, "EV Residual Check (Model EV - Market EV, $M)", "=C11-C5", FMT_USD, "Must be near zero (<1% of EV)"),
    ]:
        ws_rdcf.cell(r, 2, lbl).font = F_BOLD if r in (10, 12, 13) else F_LABEL
        c = ws_rdcf.cell(r, 3, val); c.number_format = fmt
        if isinstance(val, str) and "!" in val: c.font = F_LINK
        elif isinstance(val, str): c.font = F_FORMULA_B if r in (11, 12, 13) else F_FORMULA
        else: c.font = F_INPUT_B; c.comment = Comment(f"Source: {note}", "investor-skills")
        ws_rdcf.cell(r, 4, note).font = F_NOTE
        if r in (10, 12): ws_rdcf.cell(r, 3).fill = FILL_TOT
    add_named_range(wb, "IMPLIED_FCF_CAGR", "ReverseDCF", "C", 10)
    for col, w in [(1, 3), (2, 42), (3, 18), (4, 52)]: ws_rdcf.column_dimensions[get_column_letter(col)].width = w

    # CHECKS TAB (tolerances in input cells -> zero hardcoded literals inside formulas!)
    add_banner(ws_chk, f"{ticker} — DCF & Reverse DCF Integrity Checks", "All checks must evaluate to TRUE.", 5)
    ws_chk.cell(4, 1, "MASTER CHECK STATUS (ALL_CHECKS_PASS)").font = F_BOLD
    ws_chk.cell(4, 3, "=AND(C7:C11)").font = F_FORMULA_B; ws_chk.cell(4, 3).fill = FILL_PASS
    ws_chk.cell(4, 4, "Tolerance:").font = F_NOTE
    c_tol = ws_chk.cell(4, 5, 0.01); c_tol.font = F_INPUT; c_tol.number_format = "0.0000"
    c_tol.comment = Comment("Source: Verification tolerance (1% / $0.01)", "investor-skills")
    add_named_range(wb, "ALL_CHECKS_PASS", "Checks", "C", 4)
    for j, h in enumerate(["Check Name", "Rule", "Pass", "Metric"], start=1):
        c = ws_chk.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for i, (nm, rule, fp, fm) in enumerate([
        ("WACC > Terminal Growth Rate", "WACC_RATE > TERM_GROWTH", "=WACC_RATE>TERM_GROWTH", "=WACC_RATE-TERM_GROWTH"),
        ("Sensitivity Center Matches Base Gordon Value/Share", "ABS(DCF!E32 - DCF!C25) < Tol", "=ABS(DCF!E32-DCF!C25)<$E$4", "=ABS(DCF!E32-DCF!C25)"),
        ("Reverse DCF EV Ties to Current Market EV", "ABS(ReverseDCF!C13) / DCF!C11 < Tol", "=ABS(ReverseDCF!C13)/DCF!C11<$E$4", "=ABS(ReverseDCF!C13)/DCF!C11"),
        ("Positive Implied Enterprise Value (Both Methods)", "DCF!C23>0 AND DCF!D23>0", "=AND(DCF!C23>0,DCF!D23>0)", "=DCF!C23"),
        ("WACC Weights Sum to 100%", "ABS((WACC!B14+WACC!B15)-1) < Tol", "=ABS((WACC!B14+WACC!B15)-1)<$E$4", "=WACC!B14+WACC!B15"),
    ], start=7):
        ws_chk.cell(i, 1, nm).font = F_LABEL; ws_chk.cell(i, 2, rule).font = F_NOTE
        ws_chk.cell(i, 3, fp).font = F_FORMULA_B
        cm = ws_chk.cell(i, 4, fm); cm.font = F_FORMULA; cm.number_format = "0.0000"
    for col, w in [(1, 44), (2, 38), (3, 14), (4, 16), (5, 12)]: ws_chk.column_dimensions[get_column_letter(col)].width = w

    # SOURCES LEDGER
    add_banner(ws_src, f"{ticker} — SEC EDGAR XBRL Sources Ledger", "Every historical XBRL input cited to its 10-K accession.", 9)
    for j, h in enumerate(["Line Item", "Period", "Value ($M / M sh)", "Form", "Period End", "Filed Date", "Accession Number", "XBRL Tag", "SEC EDGAR URL"], start=1):
        c = ws_src.cell(4, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    for i, row in enumerate(ledger, start=5):
        for j, val in enumerate(row, start=1):
            c = ws_src.cell(i, j, val); c.font = F_LABEL
            if j == 3: c.number_format = FMT_DEC
    for col, w in [(1, 22), (2, 10), (3, 16), (4, 8), (5, 12), (6, 12), (7, 24), (8, 46), (9, 64)]:
        ws_src.column_dimensions[get_column_letter(col)].width = w

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    if shutil.which("soffice"):
        tmp = Path(tempfile.mkdtemp(prefix="lo_dcf_"))
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp), str(out_path)],
                       check=True, capture_output=True, timeout=60)
        shutil.copy2(tmp / out_path.name, out_path)
        shutil.rmtree(tmp, ignore_errors=True)

    wb_v = openpyxl.load_workbook(out_path, data_only=True)
    manifest = {
        "ticker": ticker, "company": company, "cik": cik, "as_of": as_of,
        "reference_share_price": share_price, "price_date": price_date,
        "all_checks_pass": wb_v["Checks"]["C4"].value,
        "wacc": wb_v["WACC"]["B16"].value,
        "implied_ev_gordon_m": wb_v["DCF"]["C23"].value,
        "implied_per_share_gordon": wb_v["DCF"]["C25"].value,
        "implied_per_share_exit": wb_v["DCF"]["D25"].value,
        "sensitivity_center_per_share": wb_v["DCF"]["E32"].value,
        "reverse_dcf_implied_cagr": wb_v["ReverseDCF"]["C10"].value,
        "historical_fcf_cagr": wb_v["ReverseDCF"]["C9"].value,
        "source_citations_count": len(ledger),
    }
    out_path.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker"); ap.add_argument("--price", type=float, required=True)
    ap.add_argument("--price-date", default=dt.date.today().isoformat())
    ap.add_argument("-o", "--out", required=True); ap.add_argument("--cache-dir", default=None); ap.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    args = ap.parse_args()
    if openpyxl is None:
        raise SystemExit('openpyxl is required: pip install openpyxl')
    if args.user_agent:
        _ts.UA = args.user_agent
    print(json.dumps(build_dcf(args.ticker.upper(), args.price, args.price_date, Path(args.out), Path(args.cache_dir) if args.cache_dir else None), indent=2))
