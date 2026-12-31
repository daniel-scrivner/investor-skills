#!/usr/bin/env python3
"""Look up every figure and quote in a draft in the sources it was built from. Python 3.8+, no packages, no internet.

  figures.py draft.md source1.txt source2.html ...
  figures.py draft.md .                           every readable file in this folder is a source
  figures.py draft.md sources/ --missing          only what was not found
  figures.py - source.txt                         the draft comes from standard input, so no file is left behind

For each figure in the draft it says whether the same figure is in a source, allowing for rounding and for units
($23.8 billion, 23,804 in millions, $23,804,000,000). It cannot tell whether the figure is about the right thing,
year or company: FOUND means "go and look here", not "correct". NOT FOUND is often a sum: work it out again.
A figure ledger ("ledger" in the file name, or tag_or_series in the text) and the .manifest.json of a model hold your own
figures, so they are never read as sources.
"""
import argparse, bisect, html, os, re, sys

UNIT = {"thousand": 1e3, "k": 1e3, "million": 1e6, "mn": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "b": 1e9, "trillion": 1e12, "tn": 1e12, "t": 1e12}
NUM = re.compile(r"(?<![\w.,/-])(?P<cur>[$€£])?\s?(?P<neg>[-−(])?(?P<cur2>[$€£])?\s?(?P<n>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:\s?(?P<u>thousand|million|billion|trillion|mn|bn|tn|[kKmMbBtT])\b)?\s?(?P<pct>%|percent\b|per cent\b|percentage points?\b|basis points?\b|times\b|x\b)?(?![\w]*[/-]\d)")
UNITS = r"(?:%|percent\b|per cent\b|percentage points?\b|basis points?\b|times\b|x\b|thousand\b|million\b|billion\b|trillion\b|mn\b|bn\b|tn\b)"
RANGE = re.compile(rf"(?<![\w.,/-])([$€£]?)(\d[\d,]*(?:\.\d+)?)(\s?[-–—]\s?)([$€£]?)(\d[\d,]*(?:\.\d+)?)(\s?{UNITS})?(?![\d/-])", re.I)
SPELLED = re.compile(r"\b(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|a)[ -])+(?:percent|per cent|basis points?|thousand|million|billion|trillion|times|thirds?|quarters?|fifths?|tenths?)\b|\b(?:eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(?:one|two|three|four|five|six|seven|eight|nine))?)\b|\b(?:half|halved|doubled?|tripled?|quadrupled?|twice|two-thirds|three-quarters|one-third|one-quarter)\b", re.I)
READS = (".txt", ".md", ".htm", ".html", ".csv", ".json", ".xml")
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.?"


def closed(what, to, s, end):
    """re.sub, but only up to the last place where a match can end. A broken page with many open tags would take hours otherwise."""
    stop = max((m.end() for m in re.finditer(end, s, re.I)), default=0)
    return re.sub(what, to, s[:stop], flags=re.I) + s[stop:]


def load(path):
    s = (sys.stdin.read() if path == "-" else open(path, encoding="utf-8", errors="replace").read()).replace("\0", " ")   # text saved from a PDF can hold a few null characters
    if re.search(r"<(html|body|p|div|table)\b", s[:20000], re.I):
        for t in ("script", "style", "svg"): s = closed(rf"<{t}\b[\s\S]*?</{t}>", " ", s, rf"</{t}>")
        s = re.sub(r"\s+", " ", s)
        s = closed(r"<tr\b.*?</tr>", lambda m: re.sub(r"</?(p|div|br)\b[^>]*>", " ", m.group(), flags=re.I) + "\n", s, "</tr>")   # keep a table row on one line
        s = closed(r"</(p|div|li|tr|h\d)>|<br[^>]*>", "\n", s, ">")
        s = html.unescape(closed(r"<[^>]+>", " ", s, ">"))
    return re.sub(r"[ \t]+", " ", s.replace("\u00a0", " ").replace("\ufb01", "fi").replace("\ufb02", "fl"))


def own(path):
    """A figure ledger, or the summary beside a model: written by whoever wrote the draft, so finding a figure there proves nothing."""
    name = os.path.basename(path)
    if re.search(r"(?<![A-Za-z])[Ll]edgers?(?![a-z])|(?<=[a-z])Ledgers?(?![a-z])|(?<![A-Za-z])LEDGERS?(?![A-Za-z])", name) or name.lower().endswith(".manifest.json"): return True
    return name.lower().endswith(READS) and re.search(r"\btag_or_series\b", open(path, encoding="utf-8", errors="replace").read()) is not None


def two(m):
    """"10-12%" is two figures, 10% and 12%. "2025-26" and "fiscal 2025 - 12%" are not a range, nor is "486,532 -2%" in a table: that is a figure and a fall."""
    cur, a, dash, cur2, b, unit = m.groups()
    if re.fullmatch(r"(19|20)\d\d", a) and not cur or (not unit and dash.strip() != dash): return m.group()
    if dash[0].isspace() != dash[-1].isspace() or dash != dash.strip() and float(a.replace(",", "")) > float(b.replace(",", "")): return m.group()
    return f"{cur}{a}{unit or ''} to {cur2 or cur}{b}{unit or ''}"


def numbers(line):
    clean = re.sub(r"\]\([^)]*\)|https?://\S+", lambda m: " " * len(m.group()), line)
    clean = re.sub(rf"\b\d{{1,2}} {MONTH}|{MONTH} \d{{1,2}}\b(?![.,]\d)(?!\s?{UNITS})", lambda m: " " * len(m.group()), clean)
    clean = RANGE.sub(two, clean)
    for m in NUM.finditer(clean):
        raw = m.group("n"); n = float(raw.replace(",", "")); digits = len(raw.split(".")[1]) if "." in raw else 0
        u = UNIT.get((m.group("u") or "").lower(), 1); kind = "points" if (m.group("pct") or "").startswith("basis") else "rate" if m.group("pct") else "money" if m.group("cur") or m.group("cur2") else "count"
        year = kind == "count" and u == 1 and digits == 0 and "," not in raw and 1900 <= n <= 2100
        yield dict(text=m.group().strip(), n=n, unit=u, digits=digits, kind=kind, year=year, start=m.start())


def in_order(parts, text, gap=600):
    """Every part of a cut quote, in the order the draft gives and close together."""
    spots = [m.end() for m in re.finditer(re.escape(parts[0]), text)] if parts else []
    for z in parts[1:]:
        spots = [k + len(z) for e in spots for k in [text.find(z, e, e + gap + len(z))] if k >= 0]
    return bool(spots)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("draft"); p.add_argument("sources", nargs="+"); p.add_argument("--missing", action="store_true")
    a = p.parse_args()
    files, unread, shut, mine = [], [], [], []
    for s in a.sources:
        for f in sorted(os.path.join(s, x) for x in os.listdir(s) if not x.startswith(".")) if os.path.isdir(s) else [s]:
            if os.path.abspath(f) == os.path.abspath(a.draft) or os.path.isdir(f) and not shut.append(f): continue
            if own(f): mine.append(f); continue
            with open(f, "rb") as h: top = h.read(2000)
            (unread if top.count(b"\0") > len(top) / 20 or top.startswith(b"%PDF") or (os.path.isdir(s) and not f.lower().endswith(READS)) else files).append(f)
    if shut: print("FOLDERS NOT OPENED. Give each one by name: " + ", ".join(shut) + "\n")
    if unread: print("NOT READ. Save these as text first: " + ", ".join(os.path.basename(f) for f in unread) + "\n")
    if mine: print("NOT A SOURCE. These hold your own figures, so they were left out: " + ", ".join(os.path.basename(f) for f in mine) + "\n")
    if not files:
        sys.exit("No readable sources there. Save the filings as text first.")
    pool, texts = [], {}
    for f in files:
        texts[f] = load(f)
        for i, line in enumerate(texts[f].split("\n"), 1):
            for x in numbers(line):
                pool.append((x["n"] * x["unit"], x["unit"], x["kind"], os.path.basename(f), i, x["start"], " ".join(line[max(0, x["start"] - 60):x["start"] + 40].split())))
    pool.sort(key=lambda t: t[0]); values = [t[0] for t in pool]
    draft, seen, found, missing, left = load(a.draft), set(), [], [], []
    for i, line in enumerate(draft.split("\n"), 1):
        words = set(re.findall(r"[a-z]{4,}", line.lower()))
        left += [(i, m.group()) for m in SPELLED.finditer(line)]
        for x in numbers(line):
            if x["year"] or (x["kind"] == "count" and x["n"] < 10 and x["unit"] == 1 and x["digits"] == 0):
                left.append((i, x["text"])); continue
            key = (i, x["text"])
            if key in seen: continue
            seen.add(key)
            half, hits = 0.5 * 10 ** -x["digits"] * x["unit"] + 1e-9, []
            target = x["n"] * x["unit"]
            for scale in ((1,) if x["kind"] == "rate" or target < 100 else (1, 1e-3, 1e-6, 1e-9)):   # a table in thousands or millions
                lo, hi = bisect.bisect_left(values, (target - half) * scale), bisect.bisect_right(values, (target + half) * scale)
                for t in pool[lo:hi]:
                    if scale != 1 and (t[1] != 1 or t[0] < 100): continue
                    if any((x["kind"] == k) != (t[2] == k) for k in ("rate", "points")): continue      # 14% is not "14 in Taiwan", nor 14 basis points
                    near = len(words & set(re.findall(r"[a-z]{4,}", t[6].lower())))
                    hits.append((near, t))
            hits.sort(key=lambda h: -h[0])
            (found if hits else missing).append((i, x["text"], line.strip()[:110], hits[:2], len(hits)))
    right = 0
    flat = {f: re.sub(r"[\s“”\"'’‘]+", " ", t).lower() for f, t in texts.items()}
    quotes = [q for q in re.findall(r"[“\"]([^”\"\n]{12,})[”\"]", draft) if len(q.split()) >= 4]
    print(f"{len(found) + len(missing)} figures in the draft: {len(found)} have a match in the sources, {len(missing)} do not. Dates are left out.\n")
    print("NOT FOUND. Work each one out again, or ask where it came from.")
    for i, t, line, _, _ in missing: print(f"  line {i}: {t}   | {line}")
    if not missing: print("  none")
    if left:
        print("\nNOT LOOKED UP. Years, counts under ten and figures in words. Check these by hand.")
        print("  " + "; ".join(f"line {i}: {t}" for i, t in dict.fromkeys(left)))
    if quotes:
        print("\nQUOTES")
        for q in quotes:
            parts = [re.sub(r"[\s“”\"'’‘]+", " ", z).strip(" .,;").lower() for z in re.split(r"\.\.\.|…|\[[^\]]*\]", q)]
            where = [os.path.basename(f) for f, t in flat.items() if in_order([z for z in parts if z], t)]
            right += bool(where)
            print(("  word for word in " + where[0] if where else "  NOT FOUND as written") + f": “{q[:120]}”")
    if not a.missing:
        print("\nFOUND. Open the line and check it is the right thing, year and company.")
        for i, t, line, hits, n in found:
            h = hits[0][1]; print(f"  line {i}: {t}   <- {h[3]} line {h[4]}: …{h[6]}…" + (f"   (+{n - 1} more places)" if n > 1 else ""))

    print("\nPUT THIS LINE AT THE END OF YOUR ANSWER, AS IT STANDS:")
    print(f"Look-up: {len(found) + len(missing)} figures in the draft, {len(found)} also in the sources, {len(missing)} not. " + (f"{right} of {len(quotes)} quotes word for word. " if quotes else "") + f"{len(left)} left to check by hand. Sources read: {len(files)}." + (f" Not read: {len(unread) + len(shut)}." if unread or shut else "") + " (figures.py)")

if __name__ == "__main__":
    main()
