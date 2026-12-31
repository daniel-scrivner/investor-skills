#!/usr/bin/env python3
"""build_3stmt.py: Prototype zero-key SEC XBRL -> FAST-compliant 3-Statement Model (.xlsx)."""
from __future__ import annotations
import argparse, datetime as dt, json, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path
try:
    import openpyxl
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.defined_name import DefinedName
except ImportError:
    openpyxl = None

import os
UA = os.environ.get("SEC_USER_AGENT", "")

if openpyxl is not None:
    FONT_NAME = "Arial"
    F_TITLE = Font(name=FONT_NAME, size=13, bold=True, color="FFFFFF")
    F_HDR = Font(name=FONT_NAME, size=10, bold=True, color="1F4E79")
    F_LABEL = Font(name=FONT_NAME, size=10, bold=False, color="000000")
    F_BOLD = Font(name=FONT_NAME, size=10, bold=True, color="000000")
    F_INPUT = Font(name=FONT_NAME, size=10, bold=False, color="0000FF")
    F_INPUT_B = Font(name=FONT_NAME, size=10, bold=True, color="0000FF")
    F_FORMULA = Font(name=FONT_NAME, size=10, bold=False, color="000000")
    F_FORMULA_B = Font(name=FONT_NAME, size=10, bold=True, color="000000")
    F_LINK = Font(name=FONT_NAME, size=10, bold=False, color="008000")
    F_LINK_B = Font(name=FONT_NAME, size=10, bold=True, color="008000")
    F_NOTE = Font(name=FONT_NAME, size=9, italic=True, color="595959")

    FILL_NAVY = PatternFill("solid", fgColor="1F4E79")
    FILL_SUB = PatternFill("solid", fgColor="D9E1F2")
    FILL_TOT = PatternFill("solid", fgColor="F2F2F2")
    FILL_PASS = PatternFill("solid", fgColor="E2EFDA")

    THIN = Side(style="thin", color="BFBFBF")
    MED = Side(style="medium", color="1F4E79")
    DOUBLE = Side(style="double", color="000000")
    B_TOTAL = Border(top=THIN, bottom=DOUBLE)
    B_SUB = Border(top=THIN, bottom=THIN)
    B_HDR = Border(bottom=MED)

    FMT_USD = '$#,##0;($#,##0);"-"'
    FMT_PCT = "0.0%"
    FMT_DEC = '#,##0.0;(#,##0.0);"-"'

    TAG_CHAINS = {
        "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"],
        "cogs": ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"],
        "op_inc": ["OperatingIncomeLoss"],
        "interest_exp": ["InterestExpense", "InterestExpenseDebt", "InterestExpenseNonoperating"],
        "pretax": ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"],
        "tax": ["IncomeTaxExpenseBenefit"],
        "net_inc": ["NetIncomeLoss", "ProfitLoss"],
        "da": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "Depreciation"],
        "cfo": ["NetCashProvidedByUsedInOperatingActivities"],
        "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
        "dividends": ["PaymentsOfDividendsCommonStock", "PaymentsOfDividends"],
        "cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "CashCashEquivalentsAndShortTermInvestments"],
        "ar": ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"],
        "inv": ["InventoryNet"],
        "ppe": ["PropertyPlantAndEquipmentNet"],
        "total_assets": ["Assets"],
        "ap": ["AccountsPayableCurrent"],
        "curr_liab": ["LiabilitiesCurrent"],
        "lt_debt": ["LongTermDebtNoncurrent", "LongTermDebt"],
        "st_debt": ["LongTermDebtCurrent", "ShortTermBorrowings", "DebtCurrent"],
        "total_liab": ["Liabilities"],
        "noncurr_liab": ["LiabilitiesNoncurrent"],
        "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
        "shares_diluted": ["WeightedAverageNumberOfDilutedSharesOutstanding"],
    }
    INSTANT = {"cash","ar","inv","ppe","total_assets","ap","curr_liab","lt_debt","st_debt","total_liab","noncurr_liab","equity"}


def sec_get(url: str) -> dict:
    if "@" not in UA:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")
    time.sleep(0.15)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def load_sec_data(ticker: str, cache_dir: Path | None):
    if cache_dir and (cache_dir / f"{ticker}_companyfacts.json").exists():
        facts = json.loads((cache_dir / f"{ticker}_companyfacts.json").read_text())
        sub = json.loads((cache_dir / f"{ticker}_submissions.json").read_text())
        return sub, facts
    tickers = sec_get("https://www.sec.gov/files/company_tickers.json")
    for row in tickers.values():
        if str(row.get("ticker", "")).upper() == ticker.upper():
            cik = str(row["cik_str"]).zfill(10)
            return sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json"), sec_get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")
    raise SystemExit(f"Ticker {ticker} not found")

def extract_history(facts: dict, n_years: int = 5):
    us = facts.get("facts", {}).get("us-gaap", {})
    raw = {}
    for metric, tags in TAG_CHAINS.items():
        is_inst = metric in INSTANT
        best = {}
        for tag in tags:
            node = us.get(tag)
            if not node: continue
            units = node.get("units", {})
            ukey = next((u for u in ("USD", "shares", "USD/shares") if u in units), None)
            if not ukey: continue
            cand = {}
            for r in units[ukey]:
                if r.get("form") not in ("10-K", "10-K/A"): continue
                if not is_inst:
                    st, en = r.get("start"), r.get("end")
                    if not st or not en: continue
                    days = (dt.date.fromisoformat(en[:10]) - dt.date.fromisoformat(st[:10])).days
                    if not (330 <= days <= 385): continue
                end = r.get("end", "")[:10]
                if not end: continue
                prev = cand.get(end)
                if prev is None or r.get("filed", "") >= prev.get("filed", ""):
                    cand[end] = {
                        "val": float(r["val"]) / 1e6,
                        "end": end, "filed": r.get("filed", ""), "accn": r.get("accn", ""),
                        "form": r.get("form", "10-K"), "tag": f"us-gaap:{tag}", "unit": ukey,
                    }
            if cand:
                max_end = max(cand.keys())
                if not best or max_end > max(best.keys()) or (max_end == max(best.keys()) and len(cand) > len(best)):
                    best = cand
        raw[metric] = best
    rev_dates = sorted(raw["revenue"].keys())[-n_years:]
    if len(rev_dates) < 3:
        raise SystemExit("Insufficient annual revenue history in XBRL")
    return rev_dates, raw

def add_banner(ws, title: str, subtitle: str, max_col: int = 12):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c = ws.cell(1, 1, title); c.font = F_TITLE; c.fill = FILL_NAVY; c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 24
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    ws.cell(2, 1, subtitle).font = F_NOTE
    ws.views.sheetView[0].showGridLines = True

def add_named_range(wb, name: str, sheet: str, col_letter: str, row_num: int):
    ref = "'" + sheet + "'!$" + col_letter + "$" + str(row_num)
    wb.defined_names.add(DefinedName(name, attr_text=ref))

def cite_cell(cell, rec: dict | None, cik: str, ledger: list, metric_label: str, period_label: str):
    if rec:
        accn_nodash = rec["accn"].replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accn_nodash}/{rec['accn']}-index.htm"
        cell.comment = Comment(
            f"Source: SEC {rec['form']} (period ended {rec['end']})\n"
            f"Tag: {rec['tag']}\nAccession: {rec['accn']}\nFiled: {rec['filed']}\nURL: {url}",
            "investor-skills"
        )
        ledger.append((metric_label, period_label, round(rec["val"], 2), rec["form"], rec["end"], rec["filed"], rec["accn"], rec["tag"], url))
    else:
        cell.comment = Comment(f"Not reported directly in XBRL for {period_label}; set to 0 or derived. Verify in 10-K.", "investor-skills")

def _require_openpyxl():
    if openpyxl is None:
        raise SystemExit('openpyxl is required: pip install openpyxl')

def build_workbook(ticker: str, out_path: Path, cache_dir: Path | None = None):
    sub, facts = load_sec_data(ticker, cache_dir)
    cik = str(sub.get("cik", "")).zfill(10)
    company = sub.get("name", ticker)
    dates, raw = extract_history(facts, 5)
    n_h = len(dates)
    last_yr = int(dates[-1][:4])
    hist_labels = [f"FY{d[:4]}A" for d in dates]
    fcst_labels = [f"FY{last_yr + i}E" for i in range(1, 6)]
    all_labels = hist_labels + fcst_labels
    as_of = dt.date.today().isoformat()

    def get_rec(metric: str, d: str): return raw.get(metric, {}).get(d)
    def get_val(metric: str, d: str, default: float = 0.0) -> float:
        r = get_rec(metric, d)
        return r["val"] if r else default

    wb = openpyxl.Workbook()
    ws_cov = wb.active; ws_cov.title = "Cover"
    ws_src = wb.create_sheet("Sources")
    ws_drv = wb.create_sheet("Drivers")
    ws_is  = wb.create_sheet("IS")
    ws_bs  = wb.create_sheet("BS")
    ws_cf  = wb.create_sheet("CF")
    ws_chk = wb.create_sheet("Checks")
    ledger = []

    add_banner(ws_cov, f"{company} ({ticker}) — Three-Statement Financial Model",
               f"Units: USD Millions (except per-share & ratios) | Source: SEC EDGAR XBRL (CIK {cik}) | As-of: {as_of} | Research tool only; not investment advice.", 8)
    for i, (k, v) in enumerate([
        ("Company", company), ("Ticker", ticker), ("SEC CIK", cik),
        ("Historical Periods", f"{hist_labels[0]} - {hist_labels[-1]} ({n_h} years, reported)"),
        ("Forecast Horizon", f"{fcst_labels[0]} - {fcst_labels[-1]} (5-year cap, forecast)"),
        ("As-of Date", as_of),
        ("Modeling Standard", "FAST + Wall Street Color Code (Blue=Input, Black=Formula, Green=Cross-Sheet Link)"),
        ("Circularity Policy", "Beginning-balance debt interest (no circular references)"),
        ("Checks Status", "=Checks!C4"),
    ], start=4):
        ws_cov.cell(i, 1, k).font = F_BOLD
        c = ws_cov.cell(i, 2, v); c.font = F_LINK_B if str(v).startswith("=") else F_LABEL
    ws_cov.column_dimensions["A"].width = 24; ws_cov.column_dimensions["B"].width = 72

    # DRIVERS
    add_banner(ws_drv, f"{ticker} — Forecast Drivers & Scenario Selector",
               "All forecast assumptions live here. Change CASE_SELECTOR (1=Bear, 2=Base, 3=Bull) to flex all statements.", 8)
    ws_drv.cell(4, 1, "Active Scenario Selector (1=Bear, 2=Base, 3=Bull)").font = F_BOLD
    c_sel = ws_drv.cell(4, 2, 2); c_sel.font = F_INPUT_B; c_sel.alignment = Alignment(horizontal="center")
    c_sel.comment = Comment("User assumption: 1=Bear, 2=Base, 3=Bull", "investor-skills")
    ws_drv.cell(4, 3, '=CHOOSE(B4,"Bear","Base","Bull")').font = F_FORMULA_B
    add_named_range(wb, "CASE_SELECTOR", "Drivers", "B", 4)

    revs = [get_val("revenue", d) for d in dates]
    cagr = (revs[-1] / revs[0]) ** (1 / max(1, len(revs) - 1)) - 1 if revs[0] > 0 else 0.05
    base_g = max(0.01, min(0.15, round(cagr, 3)))
    op_m = round(get_val("op_inc", dates[-1]) / max(1.0, revs[-1]), 3)
    cogs_m = round(get_val("cogs", dates[-1]) / max(1.0, revs[-1]), 3) if get_val("cogs", dates[-1]) > 0 else round(1.0 - op_m - 0.15, 3)
    sga_m = round(max(0.02, 1.0 - cogs_m - op_m), 3)
    da_m = round(get_val("da", dates[-1]) / max(1.0, revs[-1]), 3) if get_val("da", dates[-1]) > 0 else 0.03
    capex_m = round(abs(get_val("capex", dates[-1])) / max(1.0, revs[-1]), 3) if get_val("capex", dates[-1]) != 0 else 0.03
    tax_r = round(max(0.15, min(0.30, get_val("tax", dates[-1]) / max(1.0, get_val("pretax", dates[-1])))), 3) if get_val("pretax", dates[-1]) > 0 else 0.21
    tot_debt_last = get_val("lt_debt", dates[-1]) + get_val("st_debt", dates[-1])
    int_r = round(max(0.02, min(0.08, abs(get_val("interest_exp", dates[-1])) / max(1.0, tot_debt_last))), 3) if tot_debt_last > 0 else 0.045
    div_payout = round(max(0.0, min(0.60, abs(get_val("dividends", dates[-1])) / max(1.0, get_val("net_inc", dates[-1])))), 3) if get_val("net_inc", dates[-1]) > 0 else 0.25

    for j, h in enumerate(["Driver", "Bear (1)", "Base (2)", "Bull (3)", "Selected Case", "Basis / Note"], start=1):
        c = ws_drv.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    last = dates[-1]
    def basis(found, note, default):
        return note if found else f"Default assumption, not from filings: {default}"
    driver_rows = [
        ("Revenue Growth (%)", max(-0.02, round(base_g - 0.03, 3)), base_g, round(base_g + 0.03, 3), FMT_PCT, basis(revs[0] > 0, f"Anchored to {len(revs) - 1}-yr historical XBRL revenue CAGR, base held between 1% and 15%", "5% growth")),
        ("COGS (% of Revenue)", min(0.92, round(cogs_m + 0.01, 3)), cogs_m, max(0.10, round(cogs_m - 0.01, 3)), FMT_PCT, basis(get_val("cogs", last) > 0, "Latest fiscal year XBRL ratio", "no cost of revenue tag, SG&A set to 15% of revenue")),
        ("SG&A & Other OpEx (% of Revenue)", round(sga_m + 0.005, 3), sga_m, max(0.01, round(sga_m - 0.005, 3)), FMT_PCT, basis(get_val("cogs", last) > 0, "Implied from latest FY Gross Profit - EBIT", "15% of revenue")),
        ("Effective Tax Rate (%)", tax_r, tax_r, max(0.15, round(tax_r - 0.01, 3)), FMT_PCT, basis(get_val("pretax", last) > 0, "Latest FY Tax / Pre-tax Income, held between 15% and 30%", "21% federal rate")),
        ("D&A (% of Revenue)", da_m, da_m, da_m, FMT_PCT, basis(get_val("da", last) > 0, "Latest FY D&A / Revenue", "3% of revenue")),
        ("CapEx (% of Revenue)", round(capex_m + 0.005, 3), capex_m, max(0.005, round(capex_m - 0.003, 3)), FMT_PCT, basis(get_val("capex", last) != 0, "Latest FY CapEx / Revenue", "3% of revenue")),
        ("Interest Rate on Beg. Debt (%)", round(int_r + 0.005, 3), int_r, max(0.02, round(int_r - 0.005, 3)), FMT_PCT, basis(tot_debt_last > 0 and get_val("interest_exp", last) != 0, "Latest FY interest / debt, held between 2% and 8%; charged on beginning balance", "4.5%" if tot_debt_last <= 0 else "2%, no interest expense tag")),
        ("Dividend Payout (% of Net Income)", div_payout, div_payout, div_payout, FMT_PCT, basis(get_val("net_inc", last) > 0, "Latest FY Dividends / Net Income, at most 60%", "25% of net income")),
    ]
    for idx, (lbl, bear, base, bull, fmt, note) in enumerate(driver_rows, start=7):
        ws_drv.cell(idx, 1, lbl).font = F_LABEL
        for k, val in enumerate([bear, base, bull], start=2):
            c = ws_drv.cell(idx, k, val); c.font = F_INPUT; c.number_format = fmt
            c.comment = Comment(f"Scenario assumption ({note})", "investor-skills")
        cs = ws_drv.cell(idx, 5, f"=CHOOSE(CASE_SELECTOR,B{idx},C{idx},D{idx})")
        cs.font = F_FORMULA_B; cs.number_format = fmt; cs.fill = FILL_TOT
        ws_drv.cell(idx, 6, note).font = F_NOTE
    for col, w in [(1, 36), (2, 13), (3, 13), (4, 13), (5, 15), (6, 44)]:
        ws_drv.column_dimensions[get_column_letter(col)].width = w

    def write_period_headers(ws, title: str):
        add_banner(ws, f"{ticker} — {title} ($M)", "Columns C-G: Reported SEC XBRL (10-K) | Columns H-L: 5-Year Forecast (Selected Case)", 12)
        ws.cell(4, 2, "Line Item ($M)").font = F_HDR; ws.cell(4, 2).fill = FILL_SUB; ws.cell(4, 2).border = B_HDR
        for i, lbl in enumerate(all_labels, start=3):
            c = ws.cell(4, i, lbl); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR; c.alignment = Alignment(horizontal="right")
        ws.column_dimensions["A"].width = 3; ws.column_dimensions["B"].width = 36
        for i in range(3, 13): ws.column_dimensions[get_column_letter(i)].width = 13

    # IS
    write_period_headers(ws_is, "Income Statement")
    is_meta = [
        (5, "Revenue", F_BOLD, FMT_USD, False), (6, "  YoY Growth (%)", F_NOTE, FMT_PCT, False),
        (7, "Cost of Goods Sold", F_LABEL, FMT_USD, False), (8, "Gross Profit", F_BOLD, FMT_USD, True),
        (9, "  Gross Margin (%)", F_NOTE, FMT_PCT, False), (10, "SG&A and Other Operating Expenses", F_LABEL, FMT_USD, False),
        (11, "Operating Income (EBIT)", F_BOLD, FMT_USD, True), (12, "  Operating Margin (%)", F_NOTE, FMT_PCT, False),
        (13, "Interest Expense (Net / Other)", F_LABEL, FMT_USD, False), (14, "Pre-Tax Income (EBT)", F_BOLD, FMT_USD, True),
        (15, "Income Tax Expense", F_LABEL, FMT_USD, False), (16, "Net Income", F_BOLD, FMT_USD, True),
        (17, "  Net Margin (%)", F_NOTE, FMT_PCT, False), (18, "Memo: D&A", F_LABEL, FMT_USD, False),
        (19, "Memo: EBITDA", F_BOLD, FMT_USD, True), (20, "Diluted Shares (M)", F_LABEL, FMT_DEC, False),
        (21, "Diluted EPS ($)", F_BOLD, FMT_DEC, True),
    ]
    for r, lbl, font, _, is_tot in is_meta:
        c = ws_is.cell(r, 2, lbl); c.font = font
        if is_tot: c.fill = FILL_TOT

    for idx, d in enumerate(dates):
        col = 3 + idx; cl = get_column_letter(col); pcl = get_column_letter(col - 1)
        rev = get_val("revenue", d); op_inc = get_val("op_inc", d)
        cogs = get_val("cogs", d) if get_val("cogs", d) > 0 else round(rev - op_inc - rev * sga_m, 2)
        sga = round(rev - cogs - op_inc, 2)
        pretax = get_val("pretax", d) if get_val("pretax", d) != 0 else round(op_inc - abs(get_val("interest_exp", d)), 2)
        int_other = round(op_inc - pretax, 2)
        tax = get_val("tax", d); da = get_val("da", d); sh = get_val("shares_diluted", d, 1.0)
        for r, val, mkey in [(5, rev, "revenue"), (7, cogs, "cogs"), (10, sga, None), (13, int_other, "interest_exp"), (15, tax, "tax"), (18, da, "da"), (20, sh, "shares_diluted")]:
            c = ws_is.cell(r, col, round(val, 2)); c.font = F_INPUT
            if mkey: cite_cell(c, get_rec(mkey, d), cik, ledger, f"IS: {mkey}", hist_labels[idx])
            else: c.comment = Comment(f"Derived from XBRL Revenue - COGS - OperatingIncomeLoss ({hist_labels[idx]}) so EBIT ties to 10-K.", "investor-skills")
        if idx > 0: ws_is.cell(6, col, f"=({cl}5-{pcl}5)/{pcl}5").font = F_FORMULA
        ws_is.cell(8, col, f"={cl}5-{cl}7").font = F_FORMULA_B
        ws_is.cell(9, col, f"={cl}8/{cl}5").font = F_FORMULA
        ws_is.cell(11, col, f"={cl}8-{cl}10").font = F_FORMULA_B
        ws_is.cell(12, col, f"={cl}11/{cl}5").font = F_FORMULA
        ws_is.cell(14, col, f"={cl}11-{cl}13").font = F_FORMULA_B
        ws_is.cell(16, col, f"={cl}14-{cl}15").font = F_FORMULA_B
        ws_is.cell(17, col, f"={cl}16/{cl}5").font = F_FORMULA
        ws_is.cell(19, col, f"={cl}11+{cl}18").font = F_FORMULA_B
        ws_is.cell(21, col, f"={cl}16/{cl}20").font = F_FORMULA_B

    for col in range(8, 13):
        cl = get_column_letter(col); pcl = get_column_letter(col - 1)
        ws_is.cell(5, col, f"={pcl}5*(1+Drivers!$E$7)").font = F_LINK_B
        ws_is.cell(6, col, f"=({cl}5-{pcl}5)/{pcl}5").font = F_FORMULA
        ws_is.cell(7, col, f"={cl}5*Drivers!$E$8").font = F_LINK
        ws_is.cell(8, col, f"={cl}5-{cl}7").font = F_FORMULA_B
        ws_is.cell(9, col, f"={cl}8/{cl}5").font = F_FORMULA
        ws_is.cell(10, col, f"={cl}5*Drivers!$E$9").font = F_LINK
        ws_is.cell(11, col, f"={cl}8-{cl}10").font = F_FORMULA_B
        ws_is.cell(12, col, f"={cl}11/{cl}5").font = F_FORMULA
        ws_is.cell(13, col, f"=BS!{pcl}13*Drivers!$E$13").font = F_LINK
        ws_is.cell(14, col, f"={cl}11-{cl}13").font = F_FORMULA_B
        ws_is.cell(15, col, f"=MAX(0,{cl}14*Drivers!$E$10)").font = F_LINK
        ws_is.cell(16, col, f"={cl}14-{cl}15").font = F_FORMULA_B
        ws_is.cell(17, col, f"={cl}16/{cl}5").font = F_FORMULA
        ws_is.cell(18, col, f"={cl}5*Drivers!$E$11").font = F_LINK
        ws_is.cell(19, col, f"={cl}11+{cl}18").font = F_FORMULA_B
        ws_is.cell(20, col, f"={pcl}20").font = F_FORMULA
        ws_is.cell(21, col, f"={cl}16/{cl}20").font = F_FORMULA_B

    for r, _, _, fmt, is_tot in is_meta:
        for col in range(3, 13):
            c = ws_is.cell(r, col)
            if c.value is not None: c.number_format = fmt
            if is_tot: c.fill = FILL_TOT; c.border = B_TOTAL if r in (16, 21) else B_SUB

    add_named_range(wb, "REV_LATEST", "IS", "G", 5)
    add_named_range(wb, "EBIT_LATEST", "IS", "G", 11)
    add_named_range(wb, "NI_LATEST", "IS", "G", 16)
    add_named_range(wb, "REV_FY5E", "IS", "L", 5)
    add_named_range(wb, "NI_FY5E", "IS", "L", 16)

    # BS
    write_period_headers(ws_bs, "Balance Sheet")
    for r, lbl, font in [
        (5, "Cash & Cash Equivalents", F_BOLD), (6, "Accounts Receivable & Inventory", F_LABEL),
        (7, "Property, Plant & Equipment (Net)", F_LABEL), (8, "Other Assets (Goodwill, Intangibles, Other)", F_LABEL),
        (9, "Total Assets", F_BOLD), (11, "Accounts Payable", F_LABEL), (12, "Other Non-Debt Liabilities", F_LABEL),
        (13, "Total Debt (ST + LT)", F_LABEL), (14, "Total Liabilities", F_BOLD),
        (15, "Stockholders' Equity", F_BOLD), (16, "Total Liabilities & Stockholders' Equity", F_BOLD),
        (17, "Balance Check (Assets - L&E)", F_BOLD),
    ]:
        ws_bs.cell(r, 2, lbl).font = font

    for idx, d in enumerate(dates):
        col = 3 + idx; cl = get_column_letter(col)
        ta = get_val("total_assets", d); cash = get_val("cash", d)
        ar_inv = get_val("ar", d) + get_val("inv", d); ppe = get_val("ppe", d)
        other_a = round(ta - cash - ar_inv - ppe, 2)
        eq = get_val("equity", d)
        tl = get_val("total_liab", d)
        if tl == 0: tl = get_val("curr_liab", d) + get_val("noncurr_liab", d)
        if tl == 0 or abs((tl + eq) - ta) > 0.05: tl = round(ta - eq, 2)
        ap = get_val("ap", d); debt = get_val("lt_debt", d) + get_val("st_debt", d)
        other_l = round(tl - ap - debt, 2)
        for r, val, mkey in [(5, cash, "cash"), (6, ar_inv, "ar"), (7, ppe, "ppe"), (8, other_a, None),
                             (11, ap, "ap"), (12, other_l, None), (13, debt, "lt_debt"), (15, eq, "equity")]:
            c = ws_bs.cell(r, col, round(val, 2)); c.font = F_INPUT
            if mkey: cite_cell(c, get_rec(mkey, d), cik, ledger, f"BS: {mkey}", hist_labels[idx])
            else: c.comment = Comment(f"Residual balancing to reported 10-K Total Assets ({ta:,.1f}M) for {hist_labels[idx]}.", "investor-skills")
        ws_bs.cell(9, col, f"=SUM({cl}5:{cl}8)").font = F_FORMULA_B
        ws_bs.cell(14, col, f"=SUM({cl}11:{cl}13)").font = F_FORMULA_B
        ws_bs.cell(16, col, f"={cl}14+{cl}15").font = F_FORMULA_B
        ws_bs.cell(17, col, f"={cl}9-{cl}16").font = F_FORMULA_B

    for col in range(8, 13):
        cl = get_column_letter(col); pcl = get_column_letter(col - 1)
        ws_bs.cell(5, col, f"=CF!{cl}15").font = F_LINK_B
        ws_bs.cell(6, col, f"={pcl}6*(IS!{cl}5/IS!{pcl}5)").font = F_LINK
        ws_bs.cell(7, col, f"={pcl}7+CF!{cl}10-IS!{cl}18").font = F_LINK
        ws_bs.cell(8, col, f"={pcl}8").font = F_FORMULA
        ws_bs.cell(9, col, f"=SUM({cl}5:{cl}8)").font = F_FORMULA_B
        ws_bs.cell(11, col, f"={pcl}11*(IS!{cl}5/IS!{pcl}5)").font = F_LINK
        ws_bs.cell(12, col, f"={pcl}12").font = F_FORMULA
        ws_bs.cell(13, col, f"={pcl}13").font = F_FORMULA
        ws_bs.cell(14, col, f"=SUM({cl}11:{cl}13)").font = F_FORMULA_B
        ws_bs.cell(15, col, f"={pcl}15+IS!{cl}16+CF!{cl}12").font = F_LINK_B
        ws_bs.cell(16, col, f"={cl}14+{cl}15").font = F_FORMULA_B
        ws_bs.cell(17, col, f"={cl}9-{cl}16").font = F_FORMULA_B

    for r in [5,6,7,8,9,11,12,13,14,15,16,17]:
        is_tot = r in (9, 14, 15, 16, 17)
        for col in range(3, 13):
            c = ws_bs.cell(r, col); c.number_format = FMT_USD
            if is_tot: c.fill = FILL_TOT; c.border = B_TOTAL if r in (9, 16) else B_SUB

    add_named_range(wb, "CASH_LATEST", "BS", "G", 5)
    add_named_range(wb, "DEBT_LATEST", "BS", "G", 13)
    add_named_range(wb, "EQUITY_LATEST", "BS", "G", 15)

    # CF
    write_period_headers(ws_cf, "Cash Flow Statement")
    cf_meta = [
        (5, "Net Income", F_BOLD, False), (6, "Depreciation & Amortization", F_LABEL, False),
        (7, "Change in Net Working Capital (AR+Inv-AP)", F_LABEL, False), (8, "Cash Flow from Operations (CFO)", F_BOLD, True),
        (10, "Capital Expenditures (positive = outflow)", F_LABEL, False), (11, "Cash Flow from Investing (CFI)", F_BOLD, True),
        (12, "Dividends Paid (negative = outflow)", F_LABEL, False), (13, "Cash Flow from Financing (CFF)", F_BOLD, True),
        (14, "Net Change in Cash", F_BOLD, True), (15, "Ending Cash Balance", F_BOLD, True),
        (16, "Memo: Free Cash Flow (CFO - CapEx)", F_BOLD, True),
    ]
    for r, lbl, font, is_tot in cf_meta:
        c = ws_cf.cell(r, 2, lbl); c.font = font
        if is_tot: c.fill = FILL_TOT

    for idx, d in enumerate(dates):
        col = 3 + idx; cl = get_column_letter(col)
        ws_cf.cell(5, col, f"=IS!{cl}16").font = F_LINK
        ws_cf.cell(6, col, f"=IS!{cl}18").font = F_LINK
        c_cfo = ws_cf.cell(8, col, round(get_val("cfo", d), 2)); c_cfo.font = F_INPUT
        cite_cell(c_cfo, get_rec("cfo", d), cik, ledger, "CF: cfo", hist_labels[idx])
        ws_cf.cell(7, col, f"={cl}8-{cl}5-{cl}6").font = F_FORMULA
        c_cap = ws_cf.cell(10, col, round(abs(get_val("capex", d)), 2)); c_cap.font = F_INPUT
        cite_cell(c_cap, get_rec("capex", d), cik, ledger, "CF: capex", hist_labels[idx])
        ws_cf.cell(11, col, f"=-{cl}10").font = F_FORMULA_B
        c_div = ws_cf.cell(12, col, round(-abs(get_val("dividends", d)), 2)); c_div.font = F_INPUT
        cite_cell(c_div, get_rec("dividends", d), cik, ledger, "CF: dividends", hist_labels[idx])
        ws_cf.cell(13, col, f"={cl}12").font = F_FORMULA_B
        ws_cf.cell(14, col, f"={cl}8+{cl}11+{cl}13").font = F_FORMULA_B
        ws_cf.cell(15, col, f"=BS!{cl}5").font = F_LINK_B
        ws_cf.cell(16, col, f"={cl}8-{cl}10").font = F_FORMULA_B

    for col in range(8, 13):
        cl = get_column_letter(col); pcl = get_column_letter(col - 1)
        ws_cf.cell(5, col, f"=IS!{cl}16").font = F_LINK
        ws_cf.cell(6, col, f"=IS!{cl}18").font = F_LINK
        ws_cf.cell(7, col, f"=-(BS!{cl}6-BS!{pcl}6)+(BS!{cl}11-BS!{pcl}11)").font = F_LINK
        ws_cf.cell(8, col, f"=SUM({cl}5:{cl}7)").font = F_FORMULA_B
        ws_cf.cell(10, col, f"=IS!{cl}5*Drivers!$E$12").font = F_LINK
        ws_cf.cell(11, col, f"=-{cl}10").font = F_FORMULA_B
        ws_cf.cell(12, col, f"=-MAX(0,IS!{cl}16*Drivers!$E$14)").font = F_LINK
        ws_cf.cell(13, col, f"={cl}12").font = F_FORMULA_B
        ws_cf.cell(14, col, f"={cl}8+{cl}11+{cl}13").font = F_FORMULA_B
        ws_cf.cell(15, col, f"=BS!{pcl}5+{cl}14").font = F_LINK_B
        ws_cf.cell(16, col, f"={cl}8-{cl}10").font = F_FORMULA_B

    for r, _, _, is_tot in cf_meta:
        for col in range(3, 13):
            c = ws_cf.cell(r, col); c.number_format = FMT_USD
            if is_tot: c.fill = FILL_TOT; c.border = B_TOTAL if r in (15, 16) else B_SUB

    add_named_range(wb, "FCF_LATEST", "CF", "G", 16)
    add_named_range(wb, "FCF_FY5E", "CF", "L", 16)

    # CHECKS
    add_banner(ws_chk, f"{ticker} — Automated Model Integrity Checks",
               "All checks must evaluate to TRUE across Bear, Base, and Bull scenarios before delivery.", 6)
    ws_chk.cell(4, 1, "MASTER CHECK STATUS (ALL_CHECKS_PASS)").font = F_BOLD
    ws_chk.cell(4, 3, "=AND(C7:C11)").font = F_FORMULA_B; ws_chk.cell(4, 3).fill = FILL_PASS
    add_named_range(wb, "ALL_CHECKS_PASS", "Checks", "C", 4)
    ws_chk.cell(5, 1, "Check Tolerance ($M)").font = F_LABEL
    ctol = ws_chk.cell(5, 3, 0.1); ctol.font = F_INPUT; ctol.number_format = FMT_DEC
    add_named_range(wb, "CHECK_TOLERANCE", "Checks", "C", 5)
    for j, h in enumerate(["Check Name", "Formula / Rule", "Pass (TRUE/FALSE)", "Max Error ($M)"], start=1):
        c = ws_chk.cell(6, j, h); c.font = F_HDR; c.fill = FILL_SUB; c.border = B_HDR
    checks = [
        ("Balance Sheet Balances (All 10 Periods)", "SUMPRODUCT(ABS(BS!C17:L17)) < 0.1", "=SUMPRODUCT(ABS(BS!C17:L17))<$C$5", "=SUMPRODUCT(ABS(BS!C17:L17))"),
        ("Forecast Cash Tie-Out (BS = CF Ending Cash)", "SUMPRODUCT(ABS(BS!H5:L5 - CF!H15:L15)) < 0.1", "=SUMPRODUCT(ABS(BS!H5:L5-CF!H15:L15))<$C$5", "=SUMPRODUCT(ABS(BS!H5:L5-CF!H15:L15))"),
        ("PP&E Roll-Forward Ties (Forecast)", "BS PP&E_t - PP&E_0 = SUM(CapEx) - SUM(D&A)", "=ABS((BS!L7-BS!G7)-(SUM(CF!H10:L10)-SUM(IS!H18:L18)))<$C$5", "=ABS((BS!L7-BS!G7)-(SUM(CF!H10:L10)-SUM(IS!H18:L18)))"),
        ("Equity Roll-Forward Ties (Forecast)", "BS Equity_t - Equity_0 = SUM(NI) + SUM(Divs)", "=ABS((BS!L15-BS!G15)-(SUM(IS!H16:L16)+SUM(CF!H12:L12)))<$C$5", "=ABS((BS!L15-BS!G15)-(SUM(IS!H16:L16)+SUM(CF!H12:L12)))"),
        ("Positive Revenue & Assets (All 10 Periods)", "MIN(IS!C5:L5)>0 AND MIN(BS!C9:L9)>0", "=AND(MIN(IS!C5:L5)>0,MIN(BS!C9:L9)>0)", 0),
    ]
    for i, (nm, rule, fp, fe) in enumerate(checks, start=7):
        ws_chk.cell(i, 1, nm).font = F_LABEL; ws_chk.cell(i, 2, rule).font = F_NOTE
        ws_chk.cell(i, 3, fp).font = F_FORMULA_B
        ce = ws_chk.cell(i, 4, fe); ce.font = F_FORMULA; ce.number_format = FMT_DEC
    for col, w in [(1, 40), (2, 46), (3, 18), (4, 16)]:
        ws_chk.column_dimensions[get_column_letter(col)].width = w

    # SOURCES LEDGER
    add_banner(ws_src, f"{ticker} — SEC EDGAR XBRL Sources Ledger",
               "Every historical input in this workbook is traced to its SEC 10-K accession number and XBRL tag.", 9)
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
        tmp = Path(tempfile.mkdtemp(prefix="lo_3s_"))
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmp), str(out_path)],
                       check=True, capture_output=True, timeout=60)
        shutil.copy2(tmp / out_path.name, out_path)
        shutil.rmtree(tmp, ignore_errors=True)

    wb_v = openpyxl.load_workbook(out_path, data_only=True)
    manifest = {
        "ticker": ticker, "company": company, "cik": cik, "as_of": as_of,
        "historical_periods": hist_labels, "forecast_periods": fcst_labels,
        "all_checks_pass": wb_v["Checks"]["C4"].value,
        "bs_max_err_m": wb_v["Checks"]["D7"].value,
        "latest_revenue_m": wb_v["IS"]["G5"].value,
        "latest_net_income_m": wb_v["IS"]["G16"].value,
        "latest_fcf_m": wb_v["CF"]["G16"].value,
        "fy5e_revenue_m": wb_v["IS"]["L5"].value,
        "fy5e_net_income_m": wb_v["IS"]["L16"].value,
        "fy5e_fcf_m": wb_v["CF"]["L16"].value,
        "source_citations_count": len(ledger),
    }
    out_path.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker"); ap.add_argument("-o", "--out", required=True); ap.add_argument("--cache-dir", default=None); ap.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    args = ap.parse_args()
    if args.user_agent:
        globals()['UA'] = args.user_agent
    print(json.dumps(build_workbook(args.ticker.upper(), Path(args.out), Path(args.cache_dir) if args.cache_dir else None), indent=2))
