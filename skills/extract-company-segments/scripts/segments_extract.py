#!/usr/bin/env python3
"""extract-company-segments: Pull ASC 280 / IFRS 8 segment & geographic disclosures from latest SEC 10-K/20-F."""
import argparse, html, json, os, re, time, urllib.request

SEC_DELAY = 0.15

def sec_get(url, ua):
    time.sleep(SEC_DELAY)
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")

def resolve_cik(ticker_or_cik, ua):
    raw = ticker_or_cik.strip().upper()
    if raw.isdigit():
        return raw.zfill(10), raw, ""
    data = json.loads(sec_get("https://www.sec.gov/files/company_tickers.json", ua))
    for row in data.values():
        if str(row.get("ticker", "")).upper() == raw:
            return str(row["cik_str"]).zfill(10), row["ticker"].upper(), row.get("title", "")
    raise SystemExit(f"Ticker not found: {ticker_or_cik}")

def strip_html(raw):
    raw = re.sub(r"<(script|style)[^>]*>[\s\S]*?</\1>", " ", raw, flags=re.I)
    raw = re.sub(r"</(p|div|tr|h[1-6]|li|br)>", "\n", raw, flags=re.I)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return [re.sub(r"\s+", " ", line).strip() for line in txt.splitlines() if len(line.strip()) > 35]

def main():
    p = argparse.ArgumentParser(description="Extract segment & geographic disclosures from latest SEC 10-K or 20-F")
    p.add_argument("ticker", help="Ticker or CIK (e.g., COST)")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""), help="SEC User-Agent: Name you@example.com")
    p.add_argument("--max-excerpts", type=int, default=12, help="Max segment excerpts (default 12)")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")
    cik, ticker, title = resolve_cik(args.ticker, args.user_agent)
    sub = json.loads(sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent))
    rec = sub.get("filings", {}).get("recent", {})
    forms = rec.get("form", [])
    idx = next((i for i, f in enumerate(forms) if f in ("10-K", "20-F")), None)
    if idx is None:
        raise SystemExit(f"No 10-K or 20-F found for {ticker}.")
    accn = rec["accessionNumber"][idx]
    fdate = rec["filingDate"][idx]
    doc = rec["primaryDocument"][idx]
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accn.replace('-', '')}/{doc}"
    lines = strip_html(sec_get(url, args.user_agent))
    seg_rx = re.compile(r"segment reporting|reportable segments|chief operating decision maker|codm|disaggregation of revenue|geographic information|operating segments", re.I)
    hits = [l[:450] for l in lines if seg_rx.search(l)][:args.max_excerpts]
    print(f"# {sub.get('name') or title} ({ticker}) — Segment & Geographic Disclosures")
    print(f"- **Filing:** {forms[idx]} filed {fdate} ({accn}) — {url}\n")
    print("## Extracted Segment Passages [reported]")
    if not hits:
        print("- No segment passages matched; open the filing directly.")
    else:
        for h in hits:
            print(f"- {h}")

if __name__ == "__main__":
    main()
