#!/usr/bin/env python3
"""track-insiders-and-ownership: Parse raw SEC Form 4 XML & list 13D/13G filings (zero keys)."""
import argparse
import datetime as dt
import json
import os
import time
import urllib.request
import xml.etree.ElementTree as ET

SEC_DELAY = 0.15

def sec_get(url: str, user_agent: str) -> bytes:
    time.sleep(SEC_DELAY)
    req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()

def resolve_cik(ticker_or_cik: str, user_agent: str):
    raw = ticker_or_cik.strip().upper()
    if raw.isdigit():
        return raw.zfill(10), raw
    data = json.loads(sec_get("https://www.sec.gov/files/company_tickers.json", user_agent).decode("utf-8"))
    for row in data.values():
        if str(row.get("ticker", "")).upper() == raw:
            return str(row["cik_str"]).zfill(10), row["ticker"].upper()
    raise SystemExit(f"Ticker not found: {ticker_or_cik}")

def txt(el, path: str) -> str:
    node = el.find(path)
    return (node.text or "").strip() if node is not None else ""

def parse_form4(xml_bytes: bytes, accn: str, filing_date: str):
    root = ET.fromstring(xml_bytes)
    owner_name = txt(root, ".//reportingOwner/reportingOwnerId/rptOwnerName")
    title = txt(root, ".//reportingOwner/reportingOwnerRelationship/officerTitle")
    is_dir = txt(root, ".//reportingOwner/reportingOwnerRelationship/isDirector") in ("1", "true", "True")
    is_off = txt(root, ".//reportingOwner/reportingOwnerRelationship/isOfficer") in ("1", "true", "True")
    role = title or ("Director" if is_dir else ("Officer" if is_off else "10%+ / Other"))
    aff_10b5 = txt(root, ".//aff10b5One") in ("1", "true", "True")
    footnotes_text = " ".join((f.text or "") for f in root.findall(".//footnotes/footnote")).lower()
    is_10b5 = aff_10b5 or ("10b5-1" in footnotes_text)

    txns = []
    for t in root.findall(".//nonDerivativeTable/nonDerivativeTransaction"):
        code = txt(t, ".//transactionCoding/transactionCode")
        tdate = txt(t, ".//transactionDate/value") or filing_date
        sh_s = txt(t, ".//transactionAmounts/transactionShares/value")
        pr_s = txt(t, ".//transactionAmounts/transactionPricePerShare/value")
        post_s = txt(t, ".//postTransactionAmounts/sharesOwnedFollowingTransaction/value")
        ad = txt(t, ".//transactionAmounts/transactionAcquiredDisposedCode/value")
        try:
            shares = float(sh_s) if sh_s else 0.0
        except ValueError:
            shares = 0.0
        try:
            price = float(pr_s) if pr_s else None
        except ValueError:
            price = None
        try:
            post_shares = float(post_s) if post_s else None
        except ValueError:
            post_shares = None
        txns.append({
            "date": tdate, "filing_date": filing_date, "accn": accn,
            "owner": owner_name, "role": role, "code": code, "ad": ad,
            "shares": shares, "price": price,
            "value": (shares * price) if (price is not None) else None,
            "post_shares": post_shares, "is_10b5_1": is_10b5,
        })
    return txns

def main():
    p = argparse.ArgumentParser(description="Parse SEC Form 4 XML & list 13D/13G filings")
    p.add_argument("ticker", help="US ticker or CIK")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    p.add_argument("--limit", type=int, default=20, help="Max recent Form 4 filings to parse")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")

    cik, ticker = resolve_cik(args.ticker, args.user_agent)
    sub = json.loads(sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent).decode("utf-8"))
    entity = sub.get("name", ticker)
    recent = sub.get("filings", {}).get("recent", {})
    forms, fdates, accns, pdocs = recent.get("form", []), recent.get("filingDate", []), recent.get("accessionNumber", []), recent.get("primaryDocument", [])

    all_txns, errors, sched_13 = [], [], []
    parsed_f4 = 0

    for i, f in enumerate(forms):
        if f in ("SC 13D", "SC 13D/A", "SC 13G", "SC 13G/A", "SCHEDULE 13D", "SCHEDULE 13D/A", "SCHEDULE 13G", "SCHEDULE 13G/A") and len(sched_13) < 15:
            acc_nd = accns[i].replace("-", "")
            sched_13.append({"form": f, "date": fdates[i], "accn": accns[i], "url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_nd}/{pdocs[i]}"})
        if f in ("4", "4/A") and parsed_f4 < args.limit:
            parsed_f4 += 1
            raw_doc = pdocs[i].split("/")[-1]
            acc_nd = accns[i].replace("-", "")
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_nd}/{raw_doc}"
            try:
                all_txns.extend(parse_form4(sec_get(url, args.user_agent), accns[i], fdates[i]))
            except Exception as exc:
                errors.append({"accn": accns[i], "error": str(exc)})

    buys = [t for t in all_txns if t["code"] == "P"]
    sells = [t for t in all_txns if t["code"] == "S"]
    sells_disc = [t for t in sells if not t["is_10b5_1"]]
    sells_10b5 = [t for t in sells if t["is_10b5_1"]]
    code_counts = {}
    for t in all_txns:
        code_counts[t["code"]] = code_counts.get(t["code"], 0) + 1

    buy_val = sum(t["value"] or 0.0 for t in buys)
    sell_val = sum(t["value"] or 0.0 for t in sells)
    distinct_buyers = sorted(set(t["owner"] for t in buys))
    distinct_sellers = sorted(set(t["owner"] for t in sells))

    out = {
        "as_of": dt.date.today().isoformat(), "entity": entity, "ticker": ticker, "cik": cik,
        "form4s_parsed": parsed_f4, "parse_errors": errors,
        "summary": {
            "open_market_buys_count": len(buys), "open_market_buys_usd": round(buy_val, 2),
            "distinct_buyers": distinct_buyers,
            "open_market_sells_count": len(sells), "open_market_sells_usd": round(sell_val, 2),
            "sells_discretionary_count": len(sells_disc), "sells_10b5_1_count": len(sells_10b5),
            "distinct_sellers": distinct_sellers, "all_code_counts": code_counts,
        },
        "open_market_txns": buys + sells, "schedule_13_filings": sched_13,
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {entity} ({ticker}) — Insider Activity & >5% Ownership")
    print(f"**CIK:** {cik} | **Form 4s parsed:** {parsed_f4} | **As of:** {out['as_of']}\n")
    print("## Summary [calculated]")
    print(f"- **Open-Market Buys (Code P):** {len(buys)} txns, " + "$" + f"{buy_val:,.0f} across {len(distinct_buyers)} distinct insider(s)")
    print(f"- **Open-Market Sells (Code S):** {len(sells)} txns, " + "$" + f"{sell_val:,.0f} across {len(distinct_sellers)} distinct insider(s) ({len(sells_disc)} discretionary, {len(sells_10b5)} under Rule 10b5-1)")
    print(f"- **All Transaction Codes Seen [reported]:** {code_counts}")

    print("\n## Open-Market Transactions (Code P & S Only) [reported]")
    om = sorted(buys + sells, key=lambda x: x["date"], reverse=True)
    if not om:
        print("_No open-market purchases (P) or sales (S) in the parsed Form 4 window._")
    else:
        print("| Date | Insider | Role | Code | 10b5-1 | Shares | Price | Value ($) | Accn |")
        print("|---|---|---|---|---|---:|---:|---:|---|")
        for t in om[:25]:
            pr = ("$" + f"{t['price']:.2f}") if t["price"] is not None else "N/A"
            vl = ("$" + f"{t['value']:,.0f}") if t["value"] is not None else "N/A"
            yn = "Yes" if t["is_10b5_1"] else "No"
            print(f"| {t['date']} | {t['owner']} | {t['role'][:24]} | {t['code']} | {yn} | {t['shares']:,.0f} | {pr} | {vl} | {t['accn']} |")

    print("\n## Recent Schedule 13D / 13G Filings [reported]")
    if not sched_13:
        print("_None in recent submissions window._")
    else:
        for s in sched_13[:10]:
            print(f"- **{s['form']}** ({s['date']}, acc {s['accn']}): {s['url']}")

if __name__ == "__main__":
    main()
