#!/usr/bin/env python3
"""us-macro-regime-brief: Live US Macro High-Signal Pack & 4-quadrant regime from official zero-key APIs (BLS, NY Fed, US Treasury, World Bank)."""
import argparse
import csv
import datetime as dt
import io
import json
import urllib.request

UA = "Mozilla/5.0 (compatible; investor-skills/0.1)"

def http_get(url: str, data=None, content_type=None) -> str:
    import time, urllib.error
    hdrs = {"User-Agent": UA}
    if content_type:
        hdrs["Content-Type"] = content_type
    for attempt in range(3):
        req = urllib.request.Request(url, data=data, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", errors="ignore")
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise

def fetch_bls():
    yr = dt.date.today().year
    payload = json.dumps({
        "seriesid": ["CUSR0000SA0", "CUSR0000SA0L1E", "LNS14000000", "CES0000000001", "WPSFD4"],
        "startyear": str(yr - 2),
        "endyear": str(yr),
    }).encode("utf-8")
    raw = json.loads(http_get("https://api.bls.gov/publicAPI/v1/timeseries/data/", data=payload, content_type="application/json"))
    out = {}
    for s in raw.get("Results", {}).get("series", []):
        sid = s["seriesID"]
        pts = []
        for d in s.get("data", []):
            per = d.get("period", "")
            if not per.startswith("M") or per == "M13":
                continue
            ym = f"{d['year']}-{per[1:]}"
            try:
                pts.append((ym, float(d["value"])))
            except ValueError:
                pass
        pts.sort(key=lambda x: x[0])
        out[sid] = pts
    return out

def fetch_nyfed_effr():
    raw = json.loads(http_get("https://markets.newyorkfed.org/api/rates/unsecured/effr/last/150.json"))
    pts = []
    for r in raw.get("refRates", []):
        if r.get("effectiveDate") and r.get("percentRate") is not None:
            pts.append((r["effectiveDate"], float(r["percentRate"])))
    pts.sort(key=lambda x: x[0])
    return pts

def fetch_treasury_yc():
    yr = dt.date.today().year
    for y in (yr, yr - 1):
        url = f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv"
        try:
            text = http_get(url)
            rows = list(csv.DictReader(io.StringIO(text)))
            if rows:
                return rows
        except Exception:
            continue
    return []

def fetch_wb_gdp():
    raw = json.loads(http_get("https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.MKTP.KD.ZG?format=json&per_page=8"))
    if isinstance(raw, list) and len(raw) > 1:
        for row in raw[1]:
            if row.get("value") is not None:
                return row["date"], float(row["value"])
    return None, None

def main():
    p = argparse.ArgumentParser(description="US Macro High-Signal Pack & Regime Brief (zero keys)")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    bls = fetch_bls()
    effr = fetch_nyfed_effr()
    yc = fetch_treasury_yc()
    gdp_yr, gdp_val = fetch_wb_gdp()

    rows = []
    def add_bls(sid, label, mode):
        pts = bls.get(sid, [])
        if not pts:
            return None
        last_dt, last_v = pts[-1]
        yoy = ((last_v / pts[-13][1]) - 1.0) * 100.0 if (mode == "yoy" and len(pts) >= 13) else None
        d6 = None
        if mode == "yoy" and len(pts) >= 19 and yoy is not None:
            yoy_6m = ((pts[-7][1] / pts[-19][1]) - 1.0) * 100.0
            d6 = yoy - yoy_6m
        elif mode == "level" and len(pts) >= 7:
            d6 = last_v - pts[-7][1]
        rec = {"id": sid, "label": label, "source": "BLS v1", "latest_date": last_dt, "latest_val": last_v, "yoy_pct": yoy, "delta_6m_pp": d6}
        rows.append(rec)
        return rec

    r_cpi = add_bls("CUSR0000SA0", "Headline CPI (All Urban)", "yoy")
    r_core = add_bls("CUSR0000SA0L1E", "Core CPI (ex Food & Energy)", "yoy")
    r_ppi = add_bls("WPSFD4", "Final Demand PPI", "yoy")
    r_unemp = add_bls("LNS14000000", "Unemployment Rate (%)", "level")
    r_pay = add_bls("CES0000000001", "Nonfarm Payrolls (Thousands)", "yoy")

    effr_latest = effr[-1] if effr else (None, None)
    effr_d6 = (effr[-1][1] - effr[max(0, len(effr) - 126)][1]) if len(effr) >= 20 else None
    if effr_latest[0]:
        rows.append({"id": "EFFR", "label": "Effective Fed Funds Rate (%)", "source": "NY Fed", "latest_date": effr_latest[0], "latest_val": effr_latest[1], "yoy_pct": None, "delta_6m_pp": effr_d6})

    t2, t10, t3m, t_dt, spread_10_2, spread_d6 = None, None, None, None, None, None
    if yc:
        latest_yc = yc[0]  # Treasury CSV is newest-first
        t_dt = latest_yc.get("Date")
        t3m = float(latest_yc["3 Mo"]) if latest_yc.get("3 Mo") else None
        t2 = float(latest_yc["2 Yr"]) if latest_yc.get("2 Yr") else None
        t10 = float(latest_yc["10 Yr"]) if latest_yc.get("10 Yr") else None
        if t10 is not None and t2 is not None:
            spread_10_2 = t10 - t2
            if len(yc) > 120 and yc[120].get("10 Yr") and yc[120].get("2 Yr"):
                spread_d6 = spread_10_2 - (float(yc[120]["10 Yr"]) - float(yc[120]["2 Yr"]))
            rows.append({"id": "US10Y", "label": "10-Year Treasury Yield (%)", "source": "US Treasury", "latest_date": t_dt, "latest_val": t10, "yoy_pct": None, "delta_6m_pp": None})
            rows.append({"id": "US2Y", "label": "2-Year Treasury Yield (%)", "source": "US Treasury", "latest_date": t_dt, "latest_val": t2, "yoy_pct": None, "delta_6m_pp": None})
            rows.append({"id": "10Y-2Y", "label": "10Y - 2Y Yield Curve Spread (pp)", "source": "US Treasury [calc]", "latest_date": t_dt, "latest_val": round(spread_10_2, 2), "yoy_pct": None, "delta_6m_pp": spread_d6})

    if gdp_yr:
        rows.append({"id": "NY.GDP.MKTP.KD.ZG", "label": "Real GDP Annual Growth (%)", "source": "World Bank WDI", "latest_date": gdp_yr, "latest_val": gdp_val, "yoy_pct": gdp_val, "delta_6m_pp": None})

    pay_yoy = r_pay["yoy_pct"] if r_pay else None
    un_d6 = r_unemp["delta_6m_pp"] if r_unemp else None
    core_yoy = r_core["yoy_pct"] if r_core else None
    core_d6 = r_core["delta_6m_pp"] if r_core else None

    if pay_yoy is not None and pay_yoy < 0:
        growth_sig = "Contracting"
    elif pay_yoy is not None and pay_yoy >= 1.0 and (un_d6 is None or un_d6 <= 0.3):
        growth_sig = "Expanding"
    else:
        growth_sig = "Slowing"

    if core_yoy is not None and core_yoy > 2.7 and (core_d6 is None or core_d6 >= 0):
        infl_sig = "Elevated / Sticky"
    else:
        infl_sig = "Cooling / Near Target"

    quad = "Goldilocks" if (growth_sig == "Expanding" and infl_sig == "Cooling / Near Target") else (
        "Reflation" if growth_sig == "Expanding" else ("Stagflation" if infl_sig == "Elevated / Sticky" else "Disinflationary Slowdown")
    )
    curve_state = "N/A" if spread_10_2 is None else ("Inverted" if spread_10_2 < 0 else "Normal (Positive Slope)")

    out = {"as_of": dt.date.today().isoformat(), "regime": {"quadrant": quad, "growth_signal": growth_sig, "inflation_signal": infl_sig, "yield_curve": curve_state, "effr": effr_latest[1]}, "indicators": rows}
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# US Macro High-Signal Pack & Regime Brief (As of {out['as_of']})")
    print(f"## Regime Classification [calculated]: **{quad}**")
    print(f"- **Growth Signal:** {growth_sig} (Payrolls YoY: {pay_yoy:.2f}% | Unemp 6m delta: {un_d6:+.2f} pp)")
    print(f"- **Inflation Signal:** {infl_sig} (Core CPI YoY: {core_yoy:.2f}% | 6m YoY trend: {core_d6:+.2f} pp)")
    print(f"- **Policy Rate (EFFR):** {effr_latest[1]:.2f}% (as of {effr_latest[0]})")
    print(f"- **Yield Curve (10Y-2Y):** {curve_state} ({spread_10_2:+.2f} pp as of {t_dt})\n")

    print("## Official Tier-1 High-Signal Pack [reported + calculated]")
    print("| Indicator | Series / ID | Source | Latest Obs | Latest Value | YoY % | 6m Delta (pp) |")
    print("|---|---|---|---|---:|---:|---:|")
    for r in rows:
        y = f"{r['yoy_pct']:.2f}%" if r["yoy_pct"] is not None else "—"
        d6 = f"{r['delta_6m_pp']:+.2f}" if r["delta_6m_pp"] is not None else "—"
        print(f"| {r['label']} | {r['id']} | {r['source']} | {r['latest_date']} | {r['latest_val']:,.2f} | {y} | {d6} |")

if __name__ == "__main__":
    main()
