#!/usr/bin/env python3
"""analyze-portfolio: Local CSV portfolio concentration, sector/currency/geo overlap, and historical stress replay."""
import argparse, csv
from collections import defaultdict

STRESS_SCENARIOS = {
    "2008 GFC Equity Shock (-45% equities)": -0.45,
    "2022 Rate/Duration Shock (-25% growth, -10% value)": -0.22,
    "2020 Liquidity Shock (-30% broad equities)": -0.30,
    "USD +15% FX Shock (non-USD holdings)": -0.15,
}

def analyze(csv_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    if not rows:
        raise SystemExit("Portfolio CSV has no rows.")
    total = sum(float(r.get("market_value", 0) or 0) for r in rows)
    if total <= 0:
        raise SystemExit("Total market_value must be positive.")

    by_sec, by_ccy, by_geo = defaultdict(float), defaultdict(float), defaultdict(float)
    weights = []
    for r in rows:
        mv = float(r.get("market_value", 0) or 0)
        w = mv / total
        weights.append((r.get("ticker", "?"), w, mv))
        by_sec[r.get("sector", "Unknown")] += w
        by_ccy[r.get("currency", "USD")] += w
        by_geo[r.get("geography", "US")] += w

    weights.sort(key=lambda x: -x[1])
    hhi = sum(w * w for _, w, _ in weights)
    top5 = sum(w for _, w, _ in weights[:5])

    print(f"# Local Portfolio Analysis ({len(rows)} holdings, Total: {total:,.0f})")
    print(f"- **Top-5 Concentration:** {top5*100:.1f}% | **HHI:** {hhi:.3f} (Effective N: {1/hhi:.1f}) [calculated]\n")
    print("## Sector Exposure [calculated]")
    for k, v in sorted(by_sec.items(), key=lambda x: -x[1]): print(f"- {k}: {v*100:.1f}%")
    print("\n## Currency & Geography Exposure [calculated]")
    for k, v in sorted(by_ccy.items(), key=lambda x: -x[1]): print(f"- Currency {k}: {v*100:.1f}%")
    for k, v in sorted(by_geo.items(), key=lambda x: -x[1]): print(f"- Geography {k}: {v*100:.1f}%")
    print("\n## Historical Stress-Period Replay Scenarios [forecast / scenario only]")
    for name, shock in STRESS_SCENARIOS.items():
        if "FX" in name:
            non_usd = sum(v for k, v in by_ccy.items() if k.upper() != "USD")
            impact = non_usd * shock * total
            print(f"- {name}: {non_usd*shock*100:+.1f}% ({impact:+,.0f})")
        else:
            print(f"- {name}: {shock*100:+.1f}% ({shock*total:+,.0f})")
    print("\n_Local scenario analysis only. Never uploaded. No buy, sell, hold, or sizing advice._")

def main():
    p = argparse.ArgumentParser(description="Analyze local portfolio CSV for concentration, overlap, and stress scenarios")
    p.add_argument("csv_file", help="Path to local CSV with columns: ticker,market_value,sector,currency,geography")
    analyze(p.parse_args().csv_file)

if __name__ == "__main__":
    main()
