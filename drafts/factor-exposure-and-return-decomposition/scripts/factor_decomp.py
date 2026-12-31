#!/usr/bin/env python3
"""factor-exposure-and-return-decomposition: Live 6-factor Fama-French + Momentum OLS via Ken French & Yahoo Finance (zero keys)."""
import argparse
import datetime as dt
import io
import json
import math
import urllib.request
import zipfile

FF5_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_daily_CSV.zip"
MOM_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_daily_CSV.zip"

HEDGE_MAP = {
    "Mkt-RF": "SPY (broad US equity market)",
    "SMB": "IWM vs SPY (small-cap vs large-cap spread)",
    "HML": "IWD vs IWF (value vs growth spread)",
    "RMW": "QUAL (profitability / quality factor)",
    "CMA": "Defensive / low-investment tilt (no pure single ETF)",
    "Mom": "MTUM (US equity momentum)",
}

def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; investor-skills/0.1)"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()

def parse_kf_zip(url: str, expected_cols: int):
    raw = fetch_bytes(url)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        name = zf.namelist()[0]
        text = zf.read(name).decode("utf-8", errors="ignore")
    out = {}
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= expected_cols + 1 and len(parts[0]) == 8 and parts[0].isdigit():
            try:
                vals = [float(parts[i]) / 100.0 for i in range(1, expected_cols + 1)]
                if any(v <= -0.99 for v in vals):
                    continue
                d = f"{parts[0][:4]}-{parts[0][4:6]}-{parts[0][6:8]}"
                out[d] = vals
            except ValueError:
                continue
    return out

def fetch_yahoo_returns(ticker: str):
    sym = ticker.upper().replace(".", "-")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5y&interval=1d"
    data = json.loads(fetch_bytes(url).decode("utf-8"))
    res = data["chart"]["result"][0]
    ts = res["timestamp"]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose") or res["indicators"]["quote"][0]["close"]
    rows = []
    for t, px in zip(ts, adj):
        if px is not None and px > 0:
            d = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d")
            rows.append((d, float(px)))
    # Deduplicate same-day timestamps keeping last
    dedup = {}
    for d, px in rows:
        dedup[d] = px
    ordered = sorted(dedup.items())
    rets = {}
    for i in range(1, len(ordered)):
        rets[ordered[i][0]] = (ordered[i][1] / ordered[i - 1][1]) - 1.0
    return rets

def invert_matrix(m):
    n = len(m)
    aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        d = aug[col][col]
        if abs(d) < 1e-14:
            raise ValueError("Singular matrix in OLS")
        aug[col] = [x / d for x in aug[col]]
        for r in range(n):
            if r != col:
                f = aug[r][col]
                aug[r] = [aug[r][c] - f * aug[col][c] for c in range(2 * n)]
    return [row[n:] for row in aug]

def ols(X, y):
    n, k = len(y), len(X[0])
    xtx = [[sum(X[t][i] * X[t][j] for t in range(n)) for j in range(k)] for i in range(k)]
    xty = [sum(X[t][i] * y[t] for t in range(n)) for i in range(k)]
    inv = invert_matrix(xtx)
    beta = [sum(inv[i][j] * xty[j] for j in range(k)) for i in range(k)]
    yhat = [sum(X[t][j] * beta[j] for j in range(k)) for t in range(n)]
    resid = [y[t] - yhat[t] for t in range(n)]
    rss = sum(e * e for e in resid)
    ybar = sum(y) / n
    tss = sum((yt - ybar) ** 2 for yt in y)
    r2 = 1.0 - (rss / tss) if tss > 0 else 0.0
    adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / (n - k)
    s2 = rss / (n - k)
    se = [math.sqrt(max(0.0, s2 * inv[i][i])) for i in range(k)]
    tstats = [beta[i] / se[i] if se[i] > 0 else 0.0 for i in range(k)]
    resid_vol_ann = math.sqrt(s2) * math.sqrt(252.0)
    return beta, se, tstats, r2, adj_r2, resid_vol_ann, resid

def main():
    p = argparse.ArgumentParser(description="6-factor Fama-French + Momentum OLS regression (zero keys)")
    p.add_argument("ticker", help="US ticker (e.g., COST)")
    p.add_argument("--days", type=int, default=252, help="Overlapping trading days (default 252)")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    ff5 = parse_kf_zip(FF5_URL, 6)
    mom = parse_kf_zip(MOM_URL, 1)
    rets = fetch_yahoo_returns(args.ticker)

    common = sorted(set(ff5.keys()) & set(mom.keys()) & set(rets.keys()))
    if len(common) < 60:
        raise SystemExit(f"Too few overlapping trading days ({len(common)}) for {args.ticker}.")
    window = common[-args.days:]

    X, y = [], []
    fac_sums = [0.0] * 6
    for d in window:
        f5, m = ff5[d], mom[d][0]
        rf = f5[5]
        feats = [f5[0], f5[1], f5[2], f5[3], f5[4], m]
        for j in range(6):
            fac_sums[j] += feats[j]
        X.append([1.0] + feats)
        y.append(rets[d] - rf)

    beta, se, tstats, r2, adj_r2, resid_vol_ann, resid = ols(X, y)
    names = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]
    total_excess_sum = sum(y)
    alpha_contrib = beta[0] * len(window)
    alpha_ann = beta[0] * 252.0

    factors_out, hedges = [], []
    for j, nm in enumerate(names):
        b, ts = beta[j + 1], tstats[j + 1]
        contrib = b * fac_sums[j]
        sig = abs(ts) >= 2.0
        factors_out.append({
            "factor": nm, "beta": round(b, 3), "t_stat": round(ts, 2),
            "significant": sig, "factor_sum_return_pct": round(fac_sums[j] * 100.0, 2),
            "contribution_pct": round(contrib * 100.0, 2),
        })
        if sig:
            side = "Short" if b > 0 else "Long"
            hedges.append(f"{side} {HEDGE_MAP[nm]} (beta={b:+.2f}, t={ts:+.2f})")

    out = {
        "as_of": dt.date.today().isoformat(), "ticker": args.ticker.upper(),
        "window_start": window[0], "window_end": window[-1], "n_days": len(window),
        "r_squared": round(r2, 4), "adj_r_squared": round(adj_r2, 4),
        "annualized_alpha_pct": round(alpha_ann * 100.0, 2), "alpha_t_stat": round(tstats[0], 2),
        "idiosyncratic_vol_ann_pct": round(resid_vol_ann * 100.0, 2),
        "sum_excess_return_pct": round(total_excess_sum * 100.0, 2),
        "alpha_contribution_pct": round(alpha_contrib * 100.0, 2),
        "factors": factors_out, "hedge_candidates": hedges,
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"# {out['ticker']} — 6-Factor Exposure & Return Decomposition")
    print(f"**Window:** {out['window_start']} to {out['window_end']} ({out['n_days']} overlapping trading days) | **Sources:** Ken French Data Library + Yahoo Finance adjclose | **As of:** {out['as_of']}\n")
    print("## Model Fit & Alpha [calculated]")
    print(f"- **R-squared / Adj R-squared:** {out['r_squared']*100:.1f}% / {out['adj_r_squared']*100:.1f}%")
    print(f"- **Annualized Idiosyncratic Alpha:** {out['annualized_alpha_pct']:+.2f}% (t = {out['alpha_t_stat']:+.2f})")
    print(f"- **Annualized Idiosyncratic Volatility:** {out['idiosyncratic_vol_ann_pct']:.1f}%")
    print(f"- **Additive Excess Return Check:** Total = {out['sum_excess_return_pct']:+.2f}% | Alpha = {out['alpha_contribution_pct']:+.2f}% | Factors = {sum(f['contribution_pct'] for f in factors_out):+.2f}%\n")

    print("## 6-Factor Loadings & Attribution [calculated]")
    print("| Factor | Beta | t-stat | Sig (|t|>=2) | Factor Return | Contribution to Excess Return |")
    print("|---|---:|---:|---|---:|---:|")
    for f in factors_out:
        print(f"| {f['factor']} | {f['beta']:+.3f} | {f['t_stat']:+.2f} | {'Yes' if f['significant'] else 'No'} | {f['factor_sum_return_pct']:+.2f}% | {f['contribution_pct']:+.2f}% |")

    print("\n## Liquid ETF Hedge Candidates [inferred]")
    if not hedges:
        print("_No statistically significant factor betas (|t| >= 2.0) in this window._")
    else:
        for h in hedges:
            print(f"- {h}")

if __name__ == "__main__":
    main()
