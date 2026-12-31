#!/usr/bin/env python3
"""check-dilution-and-capital-structure: Transparent 0-100 Dilution Risk Score from SEC EDGAR (zero keys)."""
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
        return raw.zfill(10), raw
    data = sec_get_json("https://www.sec.gov/files/company_tickers.json", user_agent)
    for row in data.values():
        if str(row.get("ticker", "")).upper() == raw:
            return str(row["cik_str"]).zfill(10), row["ticker"].upper()
    raise SystemExit(f"Ticker not found: {ticker_or_cik}")

def pdate(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])

def annual_series(facts: dict, tags, units=("USD", "shares"), instant=False) -> dict:
    gaap = facts.get("facts", {}).get("us-gaap", {})
    out = {}
    for tag in tags:
        node = gaap.get(tag)
        if not node:
            continue
        u = next((k for k in units if k in node.get("units", {})), None)
        if not u:
            continue
        for it in node["units"][u]:
            if it.get("form") not in ("10-K", "10-K/A"):
                continue
            end, filed, val = it.get("end"), it.get("filed", ""), it.get("val")
            if not end or val is None:
                continue
            if not instant:
                st = it.get("start")
                if not st or not (330 <= (pdate(end) - pdate(st)).days <= 385):
                    continue
            if end not in out or filed > out[end]["filed"]:
                out[end] = {"val": float(val), "filed": filed, "accn": it.get("accn", "")}
    return out

def main():
    p = argparse.ArgumentParser(description="Dilution & capital structure audit from SEC EDGAR")
    p.add_argument("ticker")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")

    cik, ticker = resolve_cik(args.ticker, args.user_agent)
    sub = sec_get_json(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent)
    facts = sec_get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", args.user_agent)

    sh_basic = annual_series(facts, ["WeightedAverageNumberOfSharesOutstandingBasic"], units=("shares",))
    sh_dil = annual_series(facts, ["WeightedAverageNumberOfDilutedSharesOutstanding"], units=("shares",))
    sbc = annual_series(facts, ["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"], units=("USD",))
    buyback = annual_series(facts, ["PaymentsForRepurchaseOfCommonStock"], units=("USD",))
    issuance = annual_series(facts, ["ProceedsFromIssuanceOfCommonStock"], units=("USD",))
    ocf = annual_series(facts, ["NetCashProvidedByUsedInOperatingActivities"], units=("USD",))
    capex = annual_series(facts, ["PaymentsToAcquirePropertyPlantAndEquipment"], units=("USD",))
    cash = annual_series(facts, ["CashAndCashEquivalentsAtCarryingValue"], units=("USD",), instant=True)
    sti = annual_series(facts, ["ShortTermInvestments", "MarketableSecuritiesCurrent"], units=("USD",), instant=True)
    ni = annual_series(facts, ["NetIncomeLoss"], units=("USD",))

    ends = sorted(set(sh_dil.keys()) | set(sh_basic.keys()))[-5:]
    rows = []
    for e in ends:
        b = sh_basic.get(e, {}).get("val")
        d = sh_dil.get(e, {}).get("val")
        s = sbc.get(e, {}).get("val")
        bb = buyback.get(e, {}).get("val")
        iss = issuance.get(e, {}).get("val")
        o = ocf.get(e, {}).get("val")
        cx = capex.get(e, {}).get("val")
        fcf = (o - cx) if (o is not None and cx is not None) else None
        tot_cash = ((cash.get(e, {}).get("val") or 0.0) + (sti.get(e, {}).get("val") or 0.0)) if (e in cash or e in sti) else None
        rows.append({"end": e, "basic_sh": b, "diluted_sh": d, "sbc": s, "buyback": bb, "issuance": iss, "fcf": fcf, "cash_and_sti": tot_cash, "net_income": ni.get(e, {}).get("val")})

    cutoff_3y = (dt.date.today() - dt.timedelta(days=365 * 3)).isoformat()
    cutoff_2y = (dt.date.today() - dt.timedelta(days=365 * 2)).isoformat()
    recent = sub.get("filings", {}).get("recent", {})
    forms, fdates, accns, pdocs, items = recent.get("form", []), recent.get("filingDate", []), recent.get("accessionNumber", []), recent.get("primaryDocument", []), recent.get("items", [])
    offering_forms, alert_8ks = [], []
    has_non_asr_2y = has_asr_2y = has_301_302_2y = False

    for i, f in enumerate(forms):
        fd = fdates[i]
        if fd < cutoff_3y:
            continue
        acc_nd = accns[i].replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_nd}/{pdocs[i]}"
        if f in ("S-3", "S-3ASR", "F-3", "F-3ASR", "424B5", "424B3", "424B4", "S-1", "F-1"):
            offering_forms.append({"form": f, "date": fd, "accn": accns[i], "url": url})
            if fd >= cutoff_2y:
                if f in ("S-3ASR", "F-3ASR"):
                    has_asr_2y = True
                else:
                    has_non_asr_2y = True
        if f in ("8-K", "8-K/A") and i < len(items):
            hit = [it for it in items[i] if it in ("3.01", "3.02", "3.03")]
            if hit:
                alert_8ks.append({"form": f, "date": fd, "accn": accns[i], "items": hit, "url": url})
                if fd >= cutoff_2y and any(h in ("3.01", "3.02") for h in hit):
                    has_301_302_2y = True

    latest = rows[-1] if rows else {}
    share_cagr = None
    if len(rows) >= 2 and rows[0]["diluted_sh"] and rows[-1]["diluted_sh"]:
        share_cagr = (rows[-1]["diluted_sh"] / rows[0]["diluted_sh"]) ** (1.0 / (len(rows) - 1)) - 1.0

    pts_sh = 0 if (share_cagr is None or share_cagr <= 0) else (5 if share_cagr <= 0.01 else (15 if share_cagr <= 0.03 else (22 if share_cagr <= 0.06 else 30)))

    l_sbc, l_fcf = latest.get("sbc"), latest.get("fcf")
    sbc_pct_fcf = (l_sbc / l_fcf) if (l_sbc is not None and l_fcf and l_fcf > 0) else None
    if l_fcf is not None and l_fcf <= 0 and (l_sbc or 0) > 0:
        pts_sbc = 25
    elif sbc_pct_fcf is None or sbc_pct_fcf < 0.05:
        pts_sbc = 0
    elif sbc_pct_fcf < 0.15:
        pts_sbc = 8
    elif sbc_pct_fcf < 0.30:
        pts_sbc = 16
    else:
        pts_sbc = 25

    runway_mo = None
    if l_fcf is not None and l_fcf > 0:
        pts_run = 0
    elif l_fcf is not None and l_fcf < 0 and latest.get("cash_and_sti") is not None:
        runway_mo = latest["cash_and_sti"] / (abs(l_fcf) / 12.0)
        pts_run = 8 if runway_mo > 36 else (15 if runway_mo >= 18 else (20 if runway_mo >= 12 else 25))
    else:
        pts_run = 10

    pts_ovh = (10 if has_non_asr_2y else (4 if has_asr_2y else 0)) + (10 if has_301_302_2y else 0)
    total_score = pts_sh + pts_sbc + pts_run + pts_ovh
    band = "Low" if total_score <= 20 else ("Moderate" if total_score <= 45 else ("Elevated" if total_score <= 70 else "High"))

    out = {
        "as_of": dt.date.today().isoformat(), "entity": sub.get("name", ticker), "ticker": ticker, "cik": cik,
        "dilution_risk_score": total_score, "band": band,
        "components": {"share_cagr_pts": pts_sh, "sbc_burden_pts": pts_sbc, "runway_pts": pts_run, "overhang_pts": pts_ovh},
        "share_cagr": share_cagr, "latest_sbc_pct_fcf": sbc_pct_fcf, "runway_months": runway_mo,
        "annual": rows, "offering_forms_3y": offering_forms[:15], "alert_8ks_3y": alert_8ks[:10],
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {out['entity']} ({ticker}) — Dilution & Capital Structure Audit")
    print(f"**CIK:** {cik} | **As of:** {out['as_of']}")
    print(f"## Dilution Risk Score: **{total_score} / 100 ({band})** [calculated]")
    sc_str = "N/A" if share_cagr is None else f"{share_cagr*100:.2f}%"
    sbc_str = "N/A" if sbc_pct_fcf is None else f"{sbc_pct_fcf*100:.1f}%"
    run_str = "Self-funding (FCF > 0)" if (l_fcf and l_fcf > 0) else (f"{runway_mo:.1f} mos" if runway_mo else "N/A")
    print(f"- Share Count CAGR ({sc_str}): **{pts_sh}/30**")
    print(f"- SBC Burden vs FCF ({sbc_str}): **{pts_sbc}/25**")
    print(f"- Cash Runway ({run_str}): **{pts_run}/25**")
    print(f"- Shelf / Offering / 8-K 3.01-3.02 Overhang (24m): **{pts_ovh}/20**\n")

    print("## 5-Year Share Count, SBC & Capital Return ($M, shares in M) [reported]")
    print("| FY End | Basic Sh | Diluted Sh | SBC ($M) | Buybacks ($M) | Issuance ($M) | FCF ($M) | Cash+STI ($M) |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    def fm(v): return "N/A" if v is None else f"{v/1e6:,.1f}"
    for r in rows:
        print(f"| {r['end']} | {fm(r['basic_sh'])} | {fm(r['diluted_sh'])} | {fm(r['sbc'])} | {fm(r['buyback'])} | {fm(r['issuance'])} | {fm(r['fcf'])} | {fm(r['cash_and_sti'])} |")

    print(f"\n## Offering / Shelf Filings (Last 3 Years: {len(offering_forms)} found)")
    for o in offering_forms[:10]:
        print(f"- **{o['form']}** ({o['date']}, acc {o['accn']}): {o['url']}")
    if alert_8ks:
        print("\n## 8-K Equity/Delisting Alerts (Items 3.01/3.02/3.03)")
        for a in alert_8ks:
            print(f"- **{a['form']}** ({a['date']}, items {','.join(a['items'])}, acc {a['accn']}): {a['url']}")

if __name__ == "__main__":
    main()
