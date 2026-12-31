#!/usr/bin/env python3
"""investigate-filing-footnotes-and-drift: Extract 10-K footnote excerpts & diff Item 1A YoY (zero keys)."""
import argparse
import datetime as dt
import html
import json
import os
import re
import time
import urllib.request

SEC_DELAY = 0.15

def sec_get(url: str, user_agent: str) -> bytes:
    time.sleep(SEC_DELAY)
    req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=60) as resp:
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

def html_to_text(raw_html: str) -> str:
    s = re.sub(r"<(script|style|ix:header|ix:hidden)[^>]*>.*?</\1>", " ", raw_html, flags=re.I | re.S)
    s = re.sub(r"</?(p|div|tr|li|h[1-6]|br|table)[^>]*>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln)

def extract_item1a(text: str) -> str:
    # Match line-anchored "Item 1A. Risk Factors" and skip Table of Contents entries (where Item 1B appears within 250 chars)
    candidates = []
    for m in re.finditer(r"(?im)^\s*item\s+1a\.?\s*[-\u2013\u2014]?\s*risk\s+factors\b.*$", text):
        tail = text[m.start():]
        if re.search(r"(?i)item\s+1b\b", tail[:250]):
            continue  # Table of Contents
        end_m = re.search(r"(?im)^\s*item\s+1[bc]\.?\b|^\s*item\s+2\.?\s*[-\u2013\u2014]?\s*properties\b", tail[400:])
        chunk = tail[:400 + end_m.start()] if end_m else tail[:120000]
        if len(chunk) > 2000:
            candidates.append(chunk)
    return max(candidates, key=len) if candidates else ""

def normalize_para(p: str) -> str:
    return re.sub(r"\W+", " ", p.lower()).strip()

def extract_topic(text: str, patterns, max_hits=2):
    start_notes = text.lower().find("notes to consolidated financial statements")
    scope = text[start_notes:] if start_notes != -1 else text[len(text)//2:]
    paras = [p for p in scope.split("\n") if len(p) > 80]
    hits = []
    for p in paras:
        if any(re.search(pat, p, re.I) for pat in patterns):
            hits.append(p[:420] + ("..." if len(p) > 420 else ""))
            if len(hits) >= max_hits:
                break
    return hits

TOPICS = {
    "lease": [r"\boperating lease", r"\bright-of-use\b", r"\blease liabilities\b"],
    "tax": [r"\beffective tax rate\b", r"\bunrecognized tax benefits\b", r"\bdeferred tax\b"],
    "revenue": [r"\brevenue recognition\b", r"\bmembership fees?\b", r"\bperformance obligation"],
    "debt": [r"\bsenior notes\b", r"\bcredit facilit", r"\bdebt covenant", r"\blong-term debt\b"],
    "segment": [r"\breportable segments?\b", r"\bchief operating decision maker\b"],
    "contingency": [r"\bcommitments and contingencies\b", r"\blegal proceedings\b", r"\bloss contingencies\b"],
}

def main():
    p = argparse.ArgumentParser(description="Extract 10-K footnotes & Item 1A risk-factor drift")
    p.add_argument("ticker")
    p.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    p.add_argument("--topic", default="all", choices=["all"] + list(TOPICS.keys()))
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if not args.user_agent or "@" not in args.user_agent:
        raise SystemExit("Provide --user-agent 'Name you@example.com' or set SEC_USER_AGENT.")

    cik, ticker = resolve_cik(args.ticker, args.user_agent)
    sub = json.loads(sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json", args.user_agent).decode("utf-8"))
    recent = sub.get("filings", {}).get("recent", {})
    tenks = []
    for i, f in enumerate(recent.get("form", [])):
        if f == "10-K":
            acc = recent["accessionNumber"][i]
            doc = recent["primaryDocument"][i]
            tenks.append({"date": recent["filingDate"][i], "accn": acc, "url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{doc}"})
            if len(tenks) == 2:
                break
    if len(tenks) < 2:
        raise SystemExit("Fewer than two 10-K filings found.")

    latest_txt = html_to_text(sec_get(tenks[0]["url"], args.user_agent).decode("utf-8", errors="ignore"))
    prior_txt = html_to_text(sec_get(tenks[1]["url"], args.user_agent).decode("utf-8", errors="ignore"))

    r_new, r_old = extract_item1a(latest_txt), extract_item1a(prior_txt)
    p_new = [x for x in r_new.split("\n") if len(x) >= 120]
    p_old = [x for x in r_old.split("\n") if len(x) >= 120]
    old_set, new_set = {normalize_para(x) for x in p_old}, {normalize_para(x) for x in p_new}

    added = [x for x in p_new if normalize_para(x) not in old_set]
    removed = [x for x in p_old if normalize_para(x) not in new_set]
    want_topics = list(TOPICS.keys()) if args.topic == "all" else [args.topic]
    footnotes = {t: extract_topic(latest_txt, TOPICS[t]) for t in want_topics}

    out = {
        "as_of": dt.date.today().isoformat(), "entity": sub.get("name", ticker), "ticker": ticker, "cik": cik,
        "latest_10k": tenks[0], "prior_10k": tenks[1],
        "item1a_drift": {
            "latest_words": len(r_new.split()), "prior_words": len(r_old.split()),
            "added_paragraphs_count": len(added), "removed_paragraphs_count": len(removed),
            "sample_added": [a[:360] + ("..." if len(a) > 360 else "") for a in added[:5]],
            "sample_removed": [r[:360] + ("..." if len(r) > 360 else "") for r in removed[:3]],
        },
        "footnotes": footnotes,
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {out['entity']} ({ticker}) — Footnotes & Item 1A Risk-Factor Drift")
    print(f"- **Latest 10-K:** {tenks[0]['date']} ({tenks[0]['accn']}) — {tenks[0]['url']}")
    print(f"- **Prior 10-K:** {tenks[1]['date']} ({tenks[1]['accn']}) — {tenks[1]['url']}\n")
    d = out["item1a_drift"]
    print("## Item 1A Risk-Factor Drift [calculated]")
    print(f"- **Word Count:** {d['prior_words']:,} -> {d['latest_words']:,} ({d['latest_words'] - d['prior_words']:+,} words)")
    print(f"- **Paragraphs Changed:** +{d['added_paragraphs_count']} added/revised | -{d['removed_paragraphs_count']} removed/revised\n")
    if d["sample_added"]:
        print("### Top Newly Added / Revised Risk Paragraphs [reported]")
        for a in d["sample_added"]:
            print(f"- {a}")
    print("\n## Footnote Excerpts from Latest 10-K [reported]")
    for t, hits in footnotes.items():
        print(f"### {t.title()}")
        if not hits:
            print("- _No matching paragraph found in Notes section._")
        for h in hits:
            print(f"- {h}")

if __name__ == "__main__":
    main()
