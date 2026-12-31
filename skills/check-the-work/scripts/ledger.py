#!/usr/bin/env python3
"""Check a draft against its figure ledger. It does not open the filings, so a wrong ledger row passes. Python 3.8+, standard library only, no network.

  ledger.py draft.md ledger.json

Checks:
1. Every ledger row carries required provenance fields: id, label, value, source, tag_or_series, period, url.
2. Every derived row (with 'formula' and 'inputs') is recomputed using a safe AST evaluator.
   - <= 1% gap: AGREE
   - > 1% and <= 5% gap: DISAGREE (show both)
   - > 5% gap: CRITICAL (>5% flag at top)
3. Every numeric figure printed in draft.md is checked against the ledger: value times "unit" (million, USD billions, $M, %).
   No unit means the value is in full, and a rate is a fraction (0.101 for 10.1%). In a row of a Markdown table a figure
   with no unit of its own may also match the value as the ledger writes it, because the heading holds the unit.
4. Exits 0 on pass (no critical/missing/schema errors), 1 on failure. Never modifies files.
"""
import ast, json, operator, re, sys

REQUIRED = ("id", "label", "value", "source", "tag_or_series", "period", "url")
UNIT = {"thousand": 1e3, "k": 1e3, "million": 1e6, "mn": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "b": 1e9, "trillion": 1e12, "tn": 1e12, "t": 1e12}
PCT = r"%|percent\b|per cent\b|percentage points?\b|pct\b"
SCALE = re.compile(r"(?<![a-z/])(?:usd|eur|gbp|jpy|sek)?(thousand|million|billion|trillion|mn|bn|tn|k|m|b|t)s?(?![a-z])", re.I)
NUM = re.compile(r"(?<![\w.,/-])(?:[$€£])?\s?(?P<neg>[-−])?\s?(?P<n>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:\s?(?P<u>thousand|million|billion|trillion|mn|bn|tn|[kKmMbBtT])\b)?\s?(?P<pct>" + PCT + r")?", re.I)

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos,
}

def safe_eval(expr, env):
    tree = ast.parse(expr, mode="eval")
    def _eval(node):
        if isinstance(node, ast.Expression): return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in env: raise ValueError(f"Unknown input '{node.id}'")
            return float(env[node.id])
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](_eval(node.operand))
        raise ValueError(f"Unsupported expression node: {type(node).__name__}")
    return _eval(tree)

def rel_gap(a, b):
    if a == b: return 0.0
    denom = abs(b) if abs(b) > 1e-12 else (abs(a) if abs(a) > 1e-12 else 1.0)
    return abs(a - b) / denom

def unit_of(unit):
    """What the unit of a ledger row stands for: (is it a rate, what to multiply the value by)."""
    if re.search(PCT, unit, re.I): return True, 0.01
    m = SCALE.search(unit)
    return False, UNIT[m.group(1).lower()] if m else 1.0

def extract_draft_numbers(text):
    clean = re.sub(r"\]\([^)]*\)|https?://\S+|\x60[^\x60]*\x60", " ", text)
    out = []
    for i, line in enumerate(clean.splitlines(), 1):
        for m in NUM.finditer(line):
            raw = m.group("n").replace(",", "")
            v = float(raw)
            if not m.group("u") and not m.group("pct") and 1900 <= v <= 2100 and "." not in raw:
                continue
            if m.group("neg"): v = -v
            u = (m.group("u") or "").lower()
            rate = bool(m.group("pct"))
            scale = 0.01 if rate else UNIT.get(u, 1.0)
            slack = min(0.05, 0.5 * 10 ** -(len(raw.split(".")[1]) if "." in raw else 0))   # rounding, in the last digit printed
            bare = not u and not rate and line.lstrip().startswith("|")
            out.append((i, m.group(0).strip(), v, rate, scale, slack, bare))
    return out

def verify(draft_path, ledger_path):
    draft = open(draft_path, encoding="utf-8", errors="replace").read()
    data = json.load(open(ledger_path, encoding="utf-8"))
    rows = data["figures"] if isinstance(data, dict) and "figures" in data else data
    if not isinstance(rows, list):
        raise SystemExit("Ledger JSON must be a list or an object with a 'figures' list.")

    critical, warnings, schema_err = [], [], []
    by_id = {}
    vals = []
    for idx, row in enumerate(rows):
        for k in REQUIRED:
            if k not in row or row[k] in (None, ""):
                schema_err.append(f"Row {idx} ({row.get('id', '?')}): missing required field '{k}'")
        if isinstance(row.get("value"), (int, float)):
            by_id[str(row.get("id", idx))] = float(row["value"])
            vals.append((float(row["value"]), *unit_of(str(row.get("unit") or "")), bool(row.get("unit"))))

    for row in rows:
        if row.get("formula"):
            env = dict(by_id)
            if isinstance(row.get("inputs"), dict):
                for k, v in row["inputs"].items():
                    env[k] = float(v)
            try:
                expected = safe_eval(row["formula"], env)
                stated = float(row["value"])
                gap = rel_gap(stated, expected)
                if gap > 0.05:
                    critical.append(f">5% GAP on {row['id']} ({row['label']}): stated={stated}, recomputed={expected:.6g} (gap={gap*100:.2f}%)")
                elif gap > 0.01:
                    warnings.append(f"1-5% DISAGREE on {row['id']} ({row['label']}): stated={stated}, recomputed={expected:.6g} (gap={gap*100:.2f}%)")
            except Exception as e:
                critical.append(f"Recomputation failed on {row.get('id', '?')}: {e}")

        if row.get("filing_value") is not None and isinstance(row.get("value"), (int, float)):
            gap = rel_gap(float(row["value"]), float(row["filing_value"]))
            if gap > 0.05:
                critical.append(f">5% FILING GAP on {row['id']} ({row['label']}): draft={row['value']}, filing={row['filing_value']} (gap={gap*100:.2f}%)")
            elif gap > 0.01:
                warnings.append(f"1-5% FILING DISAGREE on {row['id']} ({row['label']}): draft={row['value']}, filing={row['filing_value']} (gap={gap*100:.2f}%)")

    missing = []
    for line_no, token, v, rate, scale, slack, bare in extract_draft_numbers(draft):
        def agrees(value, lv_rate, lv_scale, has_unit):
            near = lambda a, b, room: rel_gap(a, b) <= 0.01 or abs(a - b) <= room + 1e-12
            if bare and near(v, value, slack): return True
            if has_unit and rate != lv_rate and (lv_rate or lv_scale != 1.0): return False   # 10.1% is not 10.1 billion
            return near(v * scale, value * lv_scale, slack * scale)
        if not any(agrees(*lv) for lv in vals):
            missing.append(f"Line {line_no}: '{token}' not found in ledger in that unit")

    if critical:
        print("CRITICAL (>5% OR RECOMPUTATION FAILURE):")
        for c in critical: print("  -", c)
    if schema_err:
        print("SCHEMA ERRORS:")
        for e in schema_err: print("  -", e)
    if missing:
        print("UNLEDGERED FIGURES IN DRAFT:")
        for m in missing: print("  -", m)
    if warnings:
        print("DISAGREEMENTS (1%-5%, SHOW BOTH):")
        for w in warnings: print("  -", w)

    ok = not (critical or schema_err or missing)
    print(f"Ledger check: {'PASS' if ok else 'FAIL'} ({len(rows)} ledger rows, {len(critical)} critical, {len(warnings)} warnings, {len(missing)} unledgered).")
    return 0 if ok else 1

def main():
    if len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0 if len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help") else 2)
    sys.exit(verify(sys.argv[1], sys.argv[2]))

if __name__ == "__main__":
    main()
