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
   No unit means the value is in full, and a rate is a fraction (0.101 for 10.1%). An unknown unit is an error.
   A figure in a Markdown table with no unit of its own takes it from the row label or the column heading. With none
   there, it is read as the full amount, and the message says so when that fails. The scale of a heading is not used for
   a figure marked x, a row per share or a row that counts things, such as employees.
   "(45.3)" alone in a table cell is read as a loss or a deduction, so it fits a row of either sign.
4. Exits 0 on pass (no critical/missing/schema errors), 1 on failure. Never modifies files.
"""
import ast, json, operator, re, sys

REQUIRED = ("id", "label", "value", "source", "tag_or_series", "period", "url")
SCALES = {1e3: "k thousand thousands", 1e6: "m mm mn mil mln million millions", 1e9: "b bn bln bil billion billions", 1e12: "t tn tln trn trillion trillions"}
UNIT = {w: n for n, words in SCALES.items() for w in words.split()}
CODES = "usd eur gbp jpy chf cny rmb hkd sgd aud cad nzd sek nok dkk inr krw twd brl mxn zar ils pln huf czk thb idr myr php sar aed".split()
MONEY = {**{c: c for c in CODES}, "$": "$", "€": "eur", "£": "gbp", "¥": "¥", "dollar": "$", "dollars": "$", "euro": "eur", "euros": "eur", "pounds": "gbp", "sterling": "gbp", "yen": "jpy", "yuan": "cny"}
DOLLARS = ("usd", "cad", "aud", "nzd", "hkd", "sgd", "twd", "brl", "mxn")
RATES = {"%": 0.01, "percent": 0.01, "percentage": 0.01, "pct": 0.01, "pp": 0.01, "ppt": 0.01, "ppts": 0.01, "bp": 1e-4, "bps": 1e-4}
COUNTS = set("count number shares share x times multiple turns points point index days weeks months quarters years hours employees people customers members subscribers users units stores warehouses locations filings holders barrels tons tonnes".split())
FILLER = set("in us of and reported diluted basic common".split())
PCT = r"%|percent\b|per cent\b|percentage[ -]points?\b|pct\b|ppts?\b|pp\b|basis[ -]points?\b|bps?\b"
CUR = r"(?:[A-Z]{1,2}\$|[$€£¥]|\b(?-i:" + "|".join(CODES).upper() + r")\s?)"
WORDS = "|".join(sorted((w for w in UNIT if len(w) > 1), key=len, reverse=True))
NUM = re.compile(r"(?<![\w.,/-])(?:(?P<neg0>[-−])(?=" + CUR + r"))?(?P<cur>" + CUR + r")?\s?(?P<neg>[-−])?\s?(?P<n>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:[\s-]?(?P<u>" + WORDS + r")\b|\s?(?P<u1>[kmbt])\b)?(?:[\s-]?(?P<pct>" + PCT + r"))?(?P<odd>[a-z]+)?", re.I)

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

# A row with one of these names is in full even under a heading in millions. Shares are left out: they often are in millions.
PER_SHARE = re.compile(r"\bEPS\b|\bper\b.*\b(?:share|ADS|ADR|unit)\b", re.I)
THINGS = re.compile(r"(?<!from )(?<!to )\b(?:employees|headcount|stores|customers|members|units|warehouses|locations)\b", re.I)
CROOKED = re.compile(r"\s?\(?(crores?|lakhs?|" + WORDS + r")\b", re.I)

def unit_of(text, label=False):
    """What a unit stands for: kind (rate, money, count, fraction or scale), what to multiply by, currency, and the words not known.
    A label is a row label or column heading: words that are not units are passed over, and a lone letter counts only beside a currency or as a capital in brackets."""
    if label: text = re.sub(r"\b(?:except|unless)\b.*|\w+\s?&\s?\w+|[\d.,]+\s?%", " ", text, flags=re.I)   # "PP&E" is not "pp", nor "5.2% notes" a rate
    s = re.sub(r"\bper\s?cent\b", "percent", re.sub(r"basis[ -]points?", "bps", text, flags=re.I), flags=re.I)
    s = re.sub(r"'?\b000'?s?\b", " thousand ", s)
    s = re.sub(r"(?:/|\bper\b).*", " count ", s, flags=re.I) if not label else re.sub(r"/\s?\w+|\bper \w+|\b\w*\d[\w-]*", " ", s, flags=re.I)
    rate = scale = money = None; kind = None; odd = []
    for m in re.finditer(r"%|[$€£¥]|[A-Za-z]+", s):
        raw, w = m.group(), m.group().lower()
        if w[:3] in CODES and w[3:] in UNIT: money, w = w[:3], w[3:]
        elif label and len(w) == 1 and w in UNIT and not (re.search(r"(?:[$€£¥]|\b(?:" + "|".join(CODES) + r"))\s?$", s[:m.start()], re.I) or raw.isupper() and re.search(r"\(\s*(?:[A-Z]{3}\s?)?$", s[:m.start()])): continue
        if w in RATES: rate = RATES[w]
        elif w in UNIT:
            if scale not in (None, UNIT[w]): odd.append(raw)
            scale = UNIT[w]
        elif w in MONEY: money = MONEY[w]
        elif w in ("ratio", "fraction", "decimal"): kind = "fraction"
        elif w in COUNTS: kind = kind or "count"
        elif w not in FILLER: odd.append(raw)
    if rate: return "rate", rate, None, []   # "% of revenue", "% YoY"
    return "money" if money else kind or ("scale" if scale else None), scale or 1.0, money, odd

def same_money(a, b):
    if a == b or not a or not b: return True
    if "$" in (a, b): return (b if a == "$" else a) in DOLLARS
    return "¥" in (a, b) and (b if a == "¥" else a) in ("jpy", "cny", "rmb")

def heading_unit(row_label, heading, corner, money):
    """The unit of a table figure that has none of its own. A rate in either place wins, then the row, the column, and the heading of the first column."""
    row, column, first = (u if u[0] in ("rate", "money", "scale") or u[1] != 1.0 else None for u in (unit_of(x, label=True) for x in (row_label, heading, corner)))
    in_full = PER_SHARE.search(row_label) and not re.search(r"\bshares\b", row_label, re.I) or not money and THINGS.search(row_label)
    above = column or first
    if above and above[0] == "money": above = ("plain", *above[1:])   # "$M" over a column of shares still means millions
    return next((u for u in (row, column) if u and u[0] == "rate"), row or (("plain", 1.0, None) if in_full else above))

def cells_of(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

def extract_draft_numbers(text):
    clean = re.sub(r"\]\([^)]*\)|https?://\S+|\x60[^\x60]*\x60", " ", text)
    out, lines, head = [], clean.splitlines(), None
    rule = [bool(re.fullmatch(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*", x)) and "|" in x for x in lines]
    for i, line in enumerate(lines, 1):
        if rule[i - 1] and i > 1: head = cells_of(lines[i - 2]); continue
        in_table = line.lstrip().startswith("|") or head is not None and "|" in line
        if not in_table: head = None
        for m in NUM.finditer(line):
            raw = m.group("n").replace(",", "")
            v, word, cur = float(raw), (m.group("u") or m.group("u1") or "").lower(), (m.group("cur") or "").strip().lower()
            if not word and not m.group("pct") and not cur and 1900 <= v <= 2100 and raw == m.group("n") and "." not in raw:
                continue
            if m.group("neg") or m.group("neg0"): v = -v
            # "(45.3)" alone in a cell is how accounts print a loss or a deduction, so a row of either sign fits it
            left, right = line[:m.start()].rsplit("|", 1)[-1].strip(), line[m.end():].split("|", 1)[0].strip()
            in_brackets = in_table and re.fullmatch(CUR + r"?\s?\(", left, re.I) is not None and right[:1] == ")" and right[1:].strip() in ("", "%", "x")
            money = MONEY.get(cur) or MONEY.get(cur[-1:]) if cur else None
            kind, scale, note = "money" if money else "plain", UNIT.get(word, 1.0), ""
            if m.group("pct"): kind, scale = "rate", unit_of(m.group("pct"))[1]
            elif in_brackets and right[1:].strip() == "%": kind, scale = "rate", 0.01
            elif m.group("odd") and money: note = f"'{m.group('odd')}' is not a known unit"
            elif money and not word and CROOKED.match(line, m.end()): note = f"'{CROOKED.match(line, m.end()).group(1)}' is not a known unit there"
            elif not word and in_table and not re.match(r"\s?(?:x|times)\b", line[m.end("n"):], re.I):
                k = line.strip().strip("|")[:max(0, m.start() - len(line) + len(line.lstrip().lstrip("|")))].count("|")
                if k:   # the first cell is the row label itself
                    at = heading_unit(cells_of(line)[0], head[k] if head and k < len(head) else "", head[0] if head else "", money)
                    if at: kind, scale, money = at[0] if at[0] in ("rate", "money") else "money" if money else "plain", at[1], money or at[2]
                    else: note = "no unit in the row label or the column heading, so it was read as the full amount"
            slack = min(0.05, 0.5 * 10 ** -(len(raw.split(".")[1]) if "." in raw else 0))   # rounding, in the last digit printed
            out.append((i, m.group(0).strip(), v, kind, scale, money, slack, note, in_brackets))
    return out

def agrees(figure, row):
    _, _, v, kind, scale, money, slack, note, in_brackets = figure
    value, r_kind, r_scale, r_money = row
    if "not a known unit" in note: return False
    fits = {"rate": ("rate", "fraction", None), "money": ("money", "scale", None)}.get(kind, ("money", "count", "fraction", "scale", None))
    if r_kind not in fits or not same_money(money, r_money): return False
    a, b = v * scale, value * r_scale
    if in_brackets and b < 0: a = -abs(a)
    return rel_gap(a, b) <= 0.01 or abs(a - b) <= slack * scale + 1e-12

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
            kind, scale, money, odd = unit_of(str(row.get("unit") or ""))
            if odd: schema_err.append(f"Row {idx} ({row.get('id', '?')}): unit '{row['unit']}' is not known ({', '.join(odd)}). Use a currency, a scale such as million, %, bps, x, ratio, count or per share")
            else: vals.append((float(row["value"]), kind, scale, money))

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
    for figure in extract_draft_numbers(draft):
        if not any(agrees(figure, r) for r in vals):
            missing.append(f"Line {figure[0]}: '{figure[1]}' not found in ledger in that unit" + (f" ({figure[7]})" if figure[7] else ""))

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
