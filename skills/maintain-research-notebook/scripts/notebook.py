#!/usr/bin/env python3
"""maintain-research-notebook: Plain-Markdown, Git-diffable research notebook under ./research/<TICKER>/."""
import argparse, datetime as dt, hashlib, json
from pathlib import Path

def init_ticker(base: Path, ticker: str, thesis: str):
    t = ticker.upper()
    d = base / t
    d.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    files = {
        "thesis.md": f"# {t} — Thesis Log\n\n## {today} (Initial Thesis)\n- **Core thesis:** {thesis or 'TBD'}\n- **Horizon:** Up to 5 years\n- **Key value drivers:** TBD\n",
        "invalidation.md": f"# {t} — Observable Invalidation Conditions\n\n| Condition | Filing / Metric to Monitor | Trigger Threshold | Status ({today}) |\n|---|---|---|---|\n| Example: Margin erosion | 10-K / 10-Q GAAP EBIT margin | < prior 5Y trough for 2 quarters | Open |\n",
        "promises.md": f"# {t} — Management Promise Log (5-Year Record)\n\n| Date | Source | Management Target | Outcome / Status | Dropped or Redefined? |\n|---|---|---|---|---|\n",
        "decisions.md": f"# {t} — Decision Journal (Process vs. Outcome)\n\n| Date | Action / Pass | Confidence (%) | Review Date | Process Grade | Outcome Notes |\n|---|---|---|---|---|---|\n",
    }
    manifest = {"ticker": t, "updated": today, "files": {}}
    for name, content in files.items():
        fp = d / name
        if not fp.exists():
            fp.write_text(content, encoding="utf-8")
        manifest["files"][name] = hashlib.sha256(fp.read_bytes()).hexdigest()
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Notebook ready at {d} ({len(manifest['files'])} tracked files, SHA-256 manifest updated).")

def main():
    p = argparse.ArgumentParser(description="Initialize or hash-update a plain-Markdown research notebook for a ticker")
    p.add_argument("ticker", help="Ticker symbol (e.g., COST)")
    p.add_argument("--root", default="research", help="Base notebook directory (default: ./research)")
    p.add_argument("--thesis", default="", help="Optional one-sentence initial thesis")
    args = p.parse_args()
    init_ticker(Path(args.root), args.ticker, args.thesis)

if __name__ == "__main__":
    main()
