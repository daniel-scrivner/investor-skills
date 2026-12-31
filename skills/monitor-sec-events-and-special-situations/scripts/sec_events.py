#!/usr/bin/env python3
"""monitor-sec-events-and-special-situations: Company 8-K event scan & market special-situations via EDGAR (zero keys)."""
import argparse
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request

SEC_DELAY = 0.15

ITEM_LABELS = {
    "1.01": "Material Definitive Agreement",
    "1.02": "Termination of Material Agreement",
    "1.03": "Bankruptcy / Receivership",
    "2.01": "Completion of Acquisition / Disposition",
    "2.05": "Exit / Disposal Costs",
    "2.06": "Material Impairments",
    "3.01": "Delisting / Listing Rule Notice",
    "4.01": "Auditor Change",
    "4.02": "Non-Reliance / Restatement",
    "5.02": "Officer / Director Change",
    "5.07": "Shareholder Voting Results",
}

SITUATION_FORMS = {
    "S-4": "Merger / Stock-Swap Registration",
    "DEFM14A": "Definitive Merger Proxy",
    "SC TO-T": "Third-Party Tender Offer",
    "SC TO-I": "Issuer Self-Tender Offer",
    "SC 13E3": "Going-Private Transaction",
    "10-12B": "Spin-Off Registration (Exchange)",
    "25-NSE": "Exchange Delisting Notice",
}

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

def run_company(ticker_or_cik: str, days: int, user_agent: str, as_json: bool):
    cik, ticker = resolve_cik(ticker_or_cik, user_agent)
    sub = sec_get_json(f"https://data.sec.gov/submissions/CIK{cik}.json", user_agent)
    cutoff = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    recent = sub.get("filings", {}).get("recent", {})
    forms, fdates, accns, pdocs, items = recent.get("form", []), recent.get("filingDate", []), recent.get("accessionNumber", []), recent.get("primaryDocument", []), recent.get("items", [])

    events = []
    red_flags = {"4.01": 0, "4.02": 0, "1.03": 0, "2.06": 0, "3.01": 0}
    for i, f in enumerate(forms):
        fd = fdates[i]
        if fd < cutoff:
            continue
        acc_nd = accns[i].replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_nd}/{pdocs[i]}"
        if f in ("8-K", "8-K/A") and i < len(items):
            matched = [it for it in items[i] if it in ITEM_LABELS]
            if matched:
                for m in matched:
                    if m in red_flags:
                        red_flags[m] += 1
                events.append({
                    "date": fd, "form": f, "codes": matched,
                    "labels": [ITEM_LABELS[m] for m in matched],
                    "accn": accns[i], "url": url,
                })
        elif f in SITUATION_FORMS:
            events.append({
                "date": fd, "form": f, "codes": [f],
                "labels": [SITUATION_FORMS[f]], "accn": accns[i], "url": url,
            })

    out = {"as_of": dt.date.today().isoformat(), "entity": sub.get("name", ticker), "ticker": ticker, "cik": cik, "lookback_days": days, "red_flag_counts": red_flags, "events": events}
    if as_json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {out['entity']} ({ticker}) — SEC Corporate Events ({days}-day lookback)")
    print(f"**CIK:** {cik} | **As of:** {out['as_of']}\n")
    print("## Red-Flag Governance Screen [reported]")
    for code, cnt in red_flags.items():
        print(f"- **Item {code} ({ITEM_LABELS[code]}):** {cnt}")
    print(f"\n## Matched Events ({len(events)} found) [reported]")
    if not events:
        print("_No tracked 8-K events or special-situation forms in lookback window._")
    else:
        print("| Date | Form | Item / Type | Accession | URL |")
        print("|---|---|---|---|---|")
        for ev in events[:25]:
            lbl = "; ".join(f"{c}: {l}" if c != l else l for c, l in zip(ev["codes"], ev["labels"]))
            print(f"| {ev['date']} | {ev['form']} | {lbl} | {ev['accn']} | {ev['url']} |")

def run_market(days: int, forms_csv: str, user_agent: str, limit: int, as_json: bool):
    end_dt = dt.date.today().isoformat()
    start_dt = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    qs = urllib.parse.urlencode({"forms": forms_csv, "dateRange": "custom", "startdt": start_dt, "enddt": end_dt})
    url = f"https://efts.sec.gov/LATEST/search-index?{qs}"
    data = sec_get_json(url, user_agent)
    hits = data.get("hits", {}).get("hits", [])
    rows = []
    seen = set()
    for h in hits:
        src = h.get("_source", {})
        acc = src.get("adsh") or h.get("_id", "").split(":")[0]
        if acc in seen:
            continue
        seen.add(acc)
        form = src.get("form", "")
        ciks = src.get("ciks", [])
        names = src.get("display_names", [])
        fdate = src.get("file_date", "")
        cik0 = str(ciks[0]).lstrip("0") if ciks else ""
        idx_url = f"https://www.sec.gov/Archives/edgar/data/{cik0}/{acc.replace('-', '')}/{acc}-index.htm" if cik0 else ""
        rows.append({
            "date": fdate, "form": form, "deal_type": SITUATION_FORMS.get(form, form),
            "issuer": names[0] if names else "", "cik": ciks[0] if ciks else "",
            "accn": acc, "url": idx_url,
        })
        if len(rows) >= limit:
            break

    out = {"as_of": end_dt, "window": f"{start_dt} to {end_dt}", "forms": forms_csv, "total_hits": data.get("hits", {}).get("total", {}).get("value"), "situations": rows}
    if as_json:
        print(json.dumps(out, indent=2))
        return

    print(f"# Market-Wide SEC Special Situations ({start_dt} to {end_dt})")
    print(f"**Forms:** {forms_csv} | **Total EFTS hits:** {out['total_hits']} | **Showing:** {len(rows)}\n")
    print("| Date | Form | Situation Type | Issuer | Accession |")
    print("|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['date']} | {r['form']} | {r['deal_type']} | {r['issuer'][:42]} | {r['accn']} |")

def main():
    p = argparse.ArgumentParser(description="Monitor SEC corporate events & special situations")
    p.add_argument("--ticker", help="Company ticker or CIK")
    p.add_argument("--market", action="store_true", help="Scan market-wide special situations via EFTS")
    p.add_argument("--forms", default="S-4,DEFM14A,SC TO-T,SC 13E3,10-12B")
    p.add_argument("--days", type=int, default=None)
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")
    if args.market:
        run_market(args.days or 14, args.forms, args.user_agent, args.limit, args.json)
    elif args.ticker:
        run_company(args.ticker, args.days or 730, args.user_agent, args.json)
    else:
        raise SystemExit("Pass --ticker <SYMBOL> or --market.")

if __name__ == "__main__":
    main()
