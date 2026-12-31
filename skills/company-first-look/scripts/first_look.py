#!/usr/bin/env python3
"""company-first-look: Pull 5 years of GAAP XBRL financials & ratios from SEC EDGAR (zero keys)."""
import argparse
import datetime as dt
import json
import os
import time
import urllib.request

SEC_DELAY = 0.15

def sec_get_json(url: str, user_agent: str) -> dict:
    time.sleep(SEC_DELAY)
    req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def resolve_cik(ticker_or_cik: str, user_agent: str):
    raw = ticker_or_cik.strip().upper()
    if raw.isdigit():
        return raw.zfill(10), raw, ""
    data = sec_get_json("https://www.sec.gov/files/company_tickers.json", user_agent)
    for row in data.values():
        if str(row.get("ticker", "")).upper() == raw:
            return str(row["cik_str"]).zfill(10), row["ticker"].upper(), row.get("title", "")
    raise SystemExit(f"Ticker not found in SEC company_tickers.json: {ticker_or_cik}")

def parse_date(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])

def extract_annual_series(facts: dict, tags, unit_pref=("USD", "EUR", "GBP", "JPY", "TWD", "SEK", "CAD", "CHF"), per_share=False, is_shares=False, instant=False):
    froot = facts.get("facts", {})
    taxonomies = [froot.get("us-gaap", {}), froot.get("ifrs-full", {})]
    by_end = {}
    used_tags = []
    for tag in tags:
        node = next((tx.get(tag) for tx in taxonomies if tx.get(tag)), None)
        if not node:
            continue
        units = node.get("units", {})
        if is_shares:
            chosen_unit = "shares" if "shares" in units else None
        elif per_share:
            chosen_unit = next((u for u in units if u.endswith("/shares")), None)
        else:
            chosen_unit = next((u for u in unit_pref if u in units), None) or next((u for u in units if u != "shares" and not u.endswith("/shares")), None)
        if not chosen_unit:
            continue
        matched_any = False
        for item in units[chosen_unit]:
            form = item.get("form", "")
            if form not in ("10-K", "10-K/A", "20-F", "20-F/A"):
                continue
            end = item.get("end")
            filed = item.get("filed", "")
            val = item.get("val")
            if not end or val is None:
                continue
            if not instant:
                start = item.get("start")
                if not start:
                    continue
                days = (parse_date(end) - parse_date(start)).days
                if not (330 <= days <= 385):
                    continue
            else:
                days = 0
            prev = by_end.get(end)
            if prev is None or filed > prev["filed"]:
                by_end[end] = {
                    "val": float(val), "end": end, "start": item.get("start", ""),
                    "days": days, "filed": filed, "accn": item.get("accn", ""),
                    "form": form, "tag": tag, "unit": chosen_unit,
                }
                matched_any = True
        if matched_any:
            used_tags.append(tag)
    return by_end, ",".join(used_tags[:2])

def fmt_m(v):
    return "N/A" if v is None else f"{v/1e6:,.1f}"

def fmt_pct(v):
    return "N/A" if v is None else f"{v*100:.1f}%"

def fmt_x(v):
    return "N/A" if v is None else f"{v:.2f}x"

def fmt_eps(v):
    return "N/A" if v is None else ("$" + f"{v:.2f}")

def main():
    p = argparse.ArgumentParser(description="5-year GAAP first look from SEC EDGAR XBRL")
    p.add_argument("ticker", help="US ticker symbol or CIK (e.g., COST)")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""), help="SEC User-Agent: Name you@example.com")
    p.add_argument("--years", type=int, default=5, help="Number of annual fiscal years (default 5)")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of markdown")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")

    cik, ticker, title = resolve_cik(args.ticker, args.user_agent)
    sub = sec_get_json(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent)
    facts = sec_get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", args.user_agent)

    entity_name = sub.get("name") or title
    sic = f"{sub.get('sic', '')} ({sub.get('sicDescription', '')})"
    fye = sub.get("fiscalYearEnd", "")

    rev, rev_tag = extract_annual_series(facts, [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues", "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenue",
    ])
    cogs, _ = extract_annual_series(facts, ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization", "CostOfSales"])
    gp, _ = extract_annual_series(facts, ["GrossProfit"])
    opinc, _ = extract_annual_series(facts, ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities"])
    ni, _ = extract_annual_series(facts, ["NetIncomeLoss", "ProfitLoss", "ProfitLossAttributableToOwnersOfParent"])
    eps, _ = extract_annual_series(facts, ["EarningsPerShareDiluted", "DilutedEarningsLossPerShare"], per_share=True)
    ocf, _ = extract_annual_series(facts, ["NetCashProvidedByUsedInOperatingActivities", "CashFlowsFromUsedInOperatingActivities"])
    capex, _ = extract_annual_series(facts, ["PaymentsToAcquirePropertyPlantAndEquipment", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"])
    da, _ = extract_annual_series(facts, ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "Depreciation"])
    sbc, _ = extract_annual_series(facts, ["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"])
    shares, _ = extract_annual_series(facts, ["WeightedAverageNumberOfDilutedSharesOutstanding", "AdjustedWeightedAverageShares"], is_shares=True)

    cash, _ = extract_annual_series(facts, ["CashAndCashEquivalentsAtCarryingValue", "CashAndCashEquivalents"], instant=True)
    sti, _ = extract_annual_series(facts, ["ShortTermInvestments", "MarketableSecuritiesCurrent"], instant=True)
    lt_debt, _ = extract_annual_series(facts, ["LongTermDebtNoncurrent", "LongTermDebt"], instant=True)
    cur_debt, _ = extract_annual_series(facts, ["LongTermDebtCurrent", "ShortTermBorrowings", "DebtCurrent"], instant=True)
    equity, _ = extract_annual_series(facts, ["StockholdersEquity"], instant=True)

    all_ends = sorted(set(rev.keys()) | set(ni.keys()))
    dedup_ends = []
    for e in all_ends:
        if dedup_ends and (parse_date(e) - parse_date(dedup_ends[-1])).days < 45:
            dedup_ends[-1] = e
        else:
            dedup_ends.append(e)
    ends = dedup_ends[-args.years:]

    def getv(series, end):
        return series[end]["val"] if end in series else None

    rows = []
    for e in ends:
        r = getv(rev, e)
        c = getv(cogs, e)
        g = getv(gp, e)
        if g is None and r is not None and c is not None:
            g = r - c
        oi = getv(opinc, e)
        net = getv(ni, e)
        o = getv(ocf, e)
        cx = getv(capex, e)
        fcf = (o - cx) if (o is not None and cx is not None) else None
        ca = getv(cash, e) or 0.0
        st = getv(sti, e) or 0.0
        tot_cash = (ca + st) if (e in cash or e in sti) else None
        td = (getv(lt_debt, e) or 0.0) + (getv(cur_debt, e) or 0.0)
        tot_debt = td if (e in lt_debt or e in cur_debt) else None
        eq = getv(equity, e)
        nd = (tot_debt - tot_cash) if (tot_debt is not None and tot_cash is not None) else None
        ic = (tot_debt + eq - tot_cash) if (tot_debt is not None and eq is not None and tot_cash is not None) else None
        dav = getv(da, e)
        ebitda = (oi + dav) if (oi is not None and dav is not None) else None
        sbcv = getv(sbc, e)
        sh = getv(shares, e)
        days = rev[e]["days"] if e in rev else (ni[e]["days"] if e in ni else 0)
        accn = rev[e]["accn"] if e in rev else (ni[e]["accn"] if e in ni else "")
        rows.append({
            "end": e, "days": days, "accn": accn,
            "revenue": r, "gross_profit": g, "operating_income": oi, "net_income": net,
            "eps_diluted": getv(eps, e), "ocf": o, "capex": cx, "fcf": fcf,
            "da": dav, "ebitda": ebitda, "sbc": sbcv, "shares_diluted": sh,
            "cash_and_sti": tot_cash, "total_debt": tot_debt, "equity": eq,
            "net_debt": nd, "invested_capital": ic,
            "gross_margin": (g / r) if (g is not None and r) else None,
            "op_margin": (oi / r) if (oi is not None and r) else None,
            "net_margin": (net / r) if (net is not None and r) else None,
            "fcf_margin": (fcf / r) if (fcf is not None and r) else None,
            "fcf_conversion": (fcf / net) if (fcf is not None and net and net > 0) else None,
            "pretax_roic": (oi / ic) if (oi is not None and ic and ic > 0) else None,
            "roe": (net / eq) if (net is not None and eq and eq > 0) else None,
            "net_debt_to_ebitda": (nd / ebitda) if (nd is not None and ebitda and ebitda > 0) else None,
            "sbc_pct_fcf": (sbcv / fcf) if (sbcv is not None and fcf and fcf > 0) else None,
        })

    recent = sub.get("filings", {}).get("recent", {})
    forms, fdates, accns, pdocs, items = recent.get("form", []), recent.get("filingDate", []), recent.get("accessionNumber", []), recent.get("primaryDocument", []), recent.get("items", [])
    key_filings = []
    seen_types = {"10-K": 0, "10-Q": 0, "DEF 14A": 0, "8-K": 0}
    limits = {"10-K": 2, "10-Q": 2, "DEF 14A": 1, "8-K": 5}
    for i, f in enumerate(forms):
        if f in seen_types and seen_types[f] < limits[f]:
            seen_types[f] += 1
            acc_nodash = accns[i].replace("-", "")
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_nodash}/{pdocs[i]}"
            key_filings.append({"form": f, "date": fdates[i], "accn": accns[i], "items": items[i] if i < len(items) else [], "url": url})

    cagrs = {}
    if len(rows) >= 2:
        n = len(rows) - 1
        if rows[0]["revenue"] and rows[-1]["revenue"] and rows[0]["revenue"] > 0:
            cagrs["revenue_cagr"] = (rows[-1]["revenue"] / rows[0]["revenue"]) ** (1.0 / n) - 1.0
        if rows[0]["fcf"] and rows[-1]["fcf"] and rows[0]["fcf"] > 0 and rows[-1]["fcf"] > 0:
            cagrs["fcf_cagr"] = (rows[-1]["fcf"] / rows[0]["fcf"]) ** (1.0 / n) - 1.0
        if rows[0]["shares_diluted"] and rows[-1]["shares_diluted"] and rows[0]["shares_diluted"] > 0:
            cagrs["shares_cagr"] = (rows[-1]["shares_diluted"] / rows[0]["shares_diluted"]) ** (1.0 / n) - 1.0

    out = {
        "as_of": dt.date.today().isoformat(),
        "entity": entity_name, "ticker": ticker, "cik": cik, "sic": sic, "fiscal_year_end": fye,
        "revenue_tag": rev_tag, "cagrs": cagrs, "annual": rows, "key_filings": key_filings,
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {entity_name} ({ticker}) — SEC EDGAR First Look")
    print(f"**CIK:** {cik} | **SIC:** {sic} | **FYE:** {fye} | **As of:** {out['as_of']} | **Revenue XBRL tag:** {rev_tag}\n")

    hdr = "| Metric ($M unless noted) | " + " | ".join(r["end"] for r in rows) + " |"
    sep = "|---|" + "|".join("---:" for _ in rows) + "|"
    print("## 5-Year GAAP Financials [reported unless noted]")
    print(hdr)
    print(sep)
    def row_line(label, key, fn):
        print(f"| {label} | " + " | ".join(fn(r[key]) for r in rows) + " |")
    row_line("Period Length (days)", "days", lambda v: str(v))
    row_line("Revenue", "revenue", fmt_m)
    row_line("Gross Profit", "gross_profit", fmt_m)
    row_line("Operating Income", "operating_income", fmt_m)
    row_line("Net Income", "net_income", fmt_m)
    row_line("Diluted EPS ($)", "eps_diluted", fmt_eps)
    row_line("Operating Cash Flow", "ocf", fmt_m)
    row_line("CapEx", "capex", fmt_m)
    row_line("Free Cash Flow [calculated]", "fcf", fmt_m)
    row_line("Stock-Based Comp", "sbc", fmt_m)
    row_line("Cash & ST Investments", "cash_and_sti", fmt_m)
    row_line("Total Debt (excl. leases)", "total_debt", fmt_m)
    row_line("Stockholders' Equity", "equity", fmt_m)
    row_line("Diluted Shares (M)", "shares_diluted", fmt_m)

    print("\n## Quality & Balance-Sheet Ratios [calculated]")
    print(hdr)
    print(sep)
    row_line("Gross Margin", "gross_margin", fmt_pct)
    row_line("Operating Margin", "op_margin", fmt_pct)
    row_line("Net Margin", "net_margin", fmt_pct)
    row_line("FCF Margin", "fcf_margin", fmt_pct)
    row_line("FCF / Net Income", "fcf_conversion", fmt_pct)
    row_line("Pre-Tax ROIC (ending IC)", "pretax_roic", fmt_pct)
    row_line("ROE (ending Equity)", "roe", fmt_pct)
    row_line("Net Debt / EBITDA", "net_debt_to_ebitda", lambda v: "N/A" if v is None else (f"Net Cash ({v:.2f}x)" if v < 0 else fmt_x(v)))
    row_line("SBC % of FCF", "sbc_pct_fcf", fmt_pct)

    print("\n## Multi-Year CAGRs [calculated]")
    for k, v in cagrs.items():
        print(f"- **{k}:** {v*100:.2f}%")

    quirks = [f"{r['end']} ({r['days']}d)" for r in rows if r["days"] and (r["days"] > 368 or r["days"] < 360)]
    if quirks:
        print(f"\n**Fiscal-year length note:** Non-standard period lengths detected: {', '.join(quirks)} (e.g., 52/53-week calendar).")

    print("\n## Latest Key Filings")
    for kf in key_filings:
        it = f" items={','.join(kf['items'])}" if kf["items"] else ""
        print(f"- **{kf['form']}** ({kf['date']}, acc {kf['accn']}{it}): {kf['url']}")

if __name__ == "__main__":
    main()
