#!/usr/bin/env python3
"""read-a-proxy: Fetch latest SEC Form DEF 14A proxy statement and extract governance & compensation excerpts."""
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
    return [re.sub(r"\s+", " ", line).strip() for line in txt.splitlines() if len(line.strip()) > 30]

TOPICS = {
    "ceo_comp": r"summary compensation table|chief executive officer|total compensation|pay ratio",
    "pay_vs_perf": r"pay versus performance|compensation actually paid|total shareholder return",
    "equity_plan": r"equity compensation plan|burn rate|overhang|shares available for future issuance",
    "board": r"board independence|independent directors|lead independent director|classified board",
    "related_party": r"certain relationships and related|related person transactions|related-party",
    "proposals": r"shareholder proposal|stockholder proposal|say-on-pay|advisory vote",
}

def main():
    p = argparse.ArgumentParser(description="Extract governance and executive-comp excerpts from latest SEC DEF 14A")
    p.add_argument("ticker", help="Ticker or CIK (e.g., COST)")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""), help="SEC User-Agent: Name you@example.com")
    p.add_argument("--max-per-topic", type=int, default=4, help="Max excerpts per topic (default 4)")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")
    cik, ticker, title = resolve_cik(args.ticker, args.user_agent)
    sub = json.loads(sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent))
    rec = sub.get("filings", {}).get("recent", {})
    forms = rec.get("form", [])
    idx = next((i for i, f in enumerate(forms) if f in ("DEF 14A", "DEF 14A/A")), None)
    if idx is None:
        raise SystemExit(f"No DEF 14A found for {ticker} (CIK {cik}). Foreign 20-F filers disclose compensation in Form 20-F Item 6.")
    accn = rec["accessionNumber"][idx]
    fdate = rec["filingDate"][idx]
    doc = rec["primaryDocument"][idx]
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accn.replace('-', '')}/{doc}"
    lines = strip_html(sec_get(url, args.user_agent))
    print(f"# {sub.get('name') or title} ({ticker}) — DEF 14A Proxy Extract")
    print(f"- **Filing:** {forms[idx]} filed {fdate} ({accn}) — {url}\n")
    for topic, pat in TOPICS.items():
        rx = re.compile(pat, re.I)
        hits = [l[:420] for l in lines if rx.search(l)][:args.max_per_topic]
        print(f"## {topic.replace('_', ' ').title()} [reported]")
        if not hits:
            print("- No matching excerpt extracted; inspect full filing.")
        else:
            for h in hits:
                print(f"- {h}")
        print()

if __name__ == "__main__":
    main()
