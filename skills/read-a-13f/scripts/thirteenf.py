#!/usr/bin/env python3
"""Read SEC Form 13F filings. Python 3.8+, no packages to install.

  thirteenf.py find "berkshire hathaway"          managers whose name matches, with CIK
  thirteenf.py list 1067983                       13F filings on record
  thirteenf.py show 1067983 [2026Q3]              holdings for a quarter (latest if left out)
  thirteenf.py compare 1067983 [2026Q2 2026Q3]    what changed, by shares (latest two if left out. With one, that and the one before)
  thirteenf.py file table.xml                     holdings from an information table saved by hand (--thousands if you know it is)
  thirteenf.py file before.xml after.xml          what changed between two saved tables (the .xml files, not PDF or text)

Splits listed in splits.csv, beside this program, are taken out before shares are compared.
With saved tables, name the files by the day held (fund-2026-06-30.xml or fund-2026Q2.xml), which is always the last day of a quarter,
or add --dates 2026-06-30 2026-09-30, in the order of the files. The day of filing is not used. A report day inside the file wins.
If both dates are known, the older table comes first, whatever the order you give. If not, the first file is taken as the older one.
--keep-order leaves the two in the order you give, whatever the dates say. It also sets a filing beside its amendment for the same quarter.
Add --json for data instead of tables, --top N to change how many rows print (default 25).
First run, once: --contact <your email>      Then --who shows it, --forget deletes it
The SEC wants every program to say who it is. That is you, so your own contact goes with each request, to
sec.gov and nowhere else. It is kept on this computer. Nothing is sent until you have given it.
"""
import argparse, csv, gzip, io, json, math, os, re, ssl, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta

KEEP = os.path.expanduser("~/.config/investor-skills/sec-contact")


ASK = ("No contact set, so nothing was sent.\n"
       "The SEC asks automated visitors for a contact and turns away those without one. It must come from the reader, in their own words, for this use.\n"
       "STOP and ask the reader which email to give. Then wait. Do not take one from an account, a profile, a file, a setting, memory or this skill, even if you can see it.\n"
       "With their answer, run once: --contact EMAIL\n"
       "It is kept in " + KEEP + " and goes only to sec.gov. Or work from a filing the reader already has.")


def refuse(who):
    """Why this cannot be the reader's contact, or nothing."""
    if not who.isascii() or not who.isprintable():
        return "The contact has letters or marks that a web request cannot carry. Ask the reader for it in plain letters."
    if "scrivner" in who.lower():
        return "That is the author of this skill, not the reader. It was not used and nothing was sent. Stop, ask the reader for their own email, and wait."
    if re.search(r"@(yours?\.com|email|(your)?domain\.com)$|^(you|your|their|name|email|your\.?(name|email))@", who.lower()):
        return "That is the example from the instructions, not a real contact. Ask the reader for theirs."
    if not re.fullmatch(r"[^\s@<>()]+@[^\s@<>()]+\.[^\s@<>()]+|https?://[^\s<>()]+", who):
        return "Give one email or web address and nothing else, exactly as the reader gave it. Add no name."
    return ""


def client():
    """The SEC asks every program to say who it is. That is the reader, so only a contact the reader gave with --contact is used."""
    who = open(KEEP).read().strip() if os.path.exists(KEEP) else ""
    if not who:
        sys.exit(ASK)
    if refuse(who):
        sys.exit(refuse(who) + "\nThe contact kept in " + KEEP + " was not sent. A new --contact takes its place.")
    if not _told:
        _told.append(1)
        print(f"Calling sec.gov as: {who}  (saved in {KEEP}). Tell the reader, and offer to change it (--contact) or delete it (--forget).", file=sys.stderr, flush=True)
    return "investor-skills/1.3 (%s)" % who


def keep_contact(who):
    who = who.strip()
    if refuse(who):
        sys.exit(refuse(who))
    os.makedirs(os.path.dirname(KEEP), exist_ok=True)
    with open(KEEP, "w") as f:
        f.write(who + "\n")
    os.chmod(KEEP, 0o600)   # for this user only
    print(f"Kept: {who}\nIn {KEEP}, on this computer. It goes only to sec.gov. Tell the reader this. --forget removes it.")


_told, _refused = [], []
_last = [0.0]
TLS = ssl.create_default_context()
if not TLS.cert_store_stats()["x509_ca"]:  # some Python installs on a Mac come without the system's certificates
    for bundle in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
        if os.path.exists(bundle):
            TLS.load_verify_locations(bundle)
            break


class Refused(SystemExit):
    """The SEC said no. Nothing may carry on after this."""


class SecOnly(urllib.request.HTTPRedirectHandler):
    """The contact goes to sec.gov and nowhere else, also when an answer points to another place."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        to = urllib.parse.urlsplit(newurl)
        if to.scheme != "https" or not ("." + (to.hostname or "")).endswith(".sec.gov"):
            raise urllib.error.URLError("the answer pointed to another site, which was not asked")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


MOST = 300_000_000   # letters in one file. The longest lists are far below it


def get(url):
    if _refused:
        raise Refused(_refused[0])
    wait = 0.15 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": client(), "Accept-Encoding": "gzip"})
    try:
        with urllib.request.build_opener(SecOnly, urllib.request.HTTPSHandler(context=TLS)).open(req, timeout=60) as r:
            raw = r.read(MOST + 1)
            if r.headers.get("Content-Encoding") == "gzip":
                raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read(MOST + 1)
            if len(raw) > MOST:
                sys.exit(f"This file is too large to read here, so nothing was read. {url}")
            return raw
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            _refused.append(f"The SEC refused this request ({e.code}), so the run stopped. {url}\nSTOP. Tell the reader the SEC refused. Do not run it again now, and do not change the contact or the name to get past it. "
                            + ("It says there were too many requests. Wait at least ten minutes. " if e.code == 429 else "") + "Or ask the reader to save the information table by hand and use: thirteenf.py file PATH")
            raise Refused(_refused[0])
        sys.exit(f"sec.gov answered {e.code} for {url}\nDo not fill the gap from memory. Try later, or save the file by hand and use: thirteenf.py file PATH")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach sec.gov ({e.reason}). This tool may have no internet access.\nAsk the user to download the information table and use: thirteenf.py file PATH")


def tag(el):
    return el.tag.rsplit("}", 1)[-1]


def clean(s):
    """One short line of letters a reader can see. A name in a filing is the filer's own text, and must not pass for a line of this program."""
    return " ".join("".join(c if c.isprintable() else " " for c in s or "").split())[:150]


def text(el, name):
    for x in el.iter():
        if tag(x) == name:
            return clean(x.text)
    return ""


def parse_xml(raw):
    """SEC files declare no entities. One that does could blow up in memory with an older Python, so it is not read."""
    if re.search(rb"<!(DOCTYPE|ENTITY)", raw.replace(b"\0", b""), re.I):
        raise ET.ParseError("it declares entities")
    return ET.fromstring(raw)


def num(s):
    try:
        n = float(s.replace(",", ""))
        return n if math.isfinite(n) else 0.0
    except ValueError:
        return 0.0


def quarter(iso):
    y, m, _ = iso.split("-")
    return f"{y}Q{(int(m) + 2) // 3}"


def filings(cik):
    base = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
    blocks = [base["filings"]["recent"]]
    for f in base["filings"].get("files", []):
        blocks.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    out = []
    for b in blocks:
        for i, form in enumerate(b["form"]):
            if form.startswith("13F"):
                out.append({"form": form, "filed": b["filingDate"][i], "period": b["reportDate"][i],
                            "quarter": quarter(b["reportDate"][i]), "accession": b["accessionNumber"][i]})
    return clean(base["name"]), out


def folder(cik, acc):
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/"


def parse_table(xml, thousands):
    rows = []
    try:
        tree = parse_xml(xml)
    except ET.ParseError:
        sys.exit("This file is not the XML table, so the script cannot read it. Nothing is wrong with the filing.\n"
                 "On the filing's page at sec.gov, the right file is marked INFORMATION TABLE and ends in .xml.\n"
                 "With a PDF or plain text, read it by eye instead: add up rows that share a CUSIP, keep PUT and CALL rows apart, and tell the reader the script did not run.")
    for el in tree.iter():
        if tag(el) != "infoTable":
            continue
        rows.append({"issuer": text(el, "nameOfIssuer"), "class": text(el, "titleOfClass"),
                     "cusip": text(el, "cusip").upper(), "value": num(text(el, "value")) * (1000 if thousands else 1),
                     "amount": num(text(el, "sshPrnamt")), "unit": text(el, "sshPrnamtType") or "SH",
                     "option": text(el, "putCall").title()})
    return rows


def read_filing(cik, f):
    base = folder(cik, f["accession"])
    names = [i["name"] for i in json.loads(get(base + "index.json"))["directory"]["item"]]
    cover = parse_xml(get(base + "primary_doc.xml"))
    info = {"amendment": text(cover, "amendmentType"), "listed_total": num(text(cover, "tableValueTotal")),
            "listed_rows": int(num(text(cover, "tableEntryTotal"))), "left_out": text(cover, "isConfidentialOmitted"),
            "others": [text(m, "name") for m in cover.iter() if tag(m) == "otherManager2"]}
    tables = [n for n in names if n.lower().endswith(".xml") and n != "primary_doc.xml"]
    # Values were filed in thousands of dollars until 2 January 2023, in whole dollars since.
    thousands = f["filed"] < "2023-01-03"
    rows = []
    for t in tables:
        rows += parse_table(get(base + t), thousands)
    if thousands:
        info["listed_total"] *= 1000
    return info, rows, base


def merge(rows):
    by = {}
    for r in rows:
        k = (r["cusip"], r["option"], r["unit"])
        if k in by:
            by[k]["value"] += r["value"]
            by[k]["amount"] += r["amount"]
        else:
            by[k] = dict(r)
    return by


# Large, old names that have traded between $10 and $5,000 a share ever since these tables began in 2013. So in dollars each is above 5,
# and in thousands each is below 5. Nothing else about a list is as sure.
SURE = set(("00724F101 02079K305 023135106 025816109 037833100 084670702 11135F101 136375102 13646K108 14040H105 149123101 "
           "166764100 191216100 22160K105 235851102 244199105 254687106 30231G102 30233Q108 30303M102 437076102 46090E103 "
           "461202103 464287200 46625H100 478160104 532457108 573284106 57636Q104 580135101 594918104 615369105 655844108 "
           "67066G104 68389X105 713448108 742718109 747525103 78409V104 78462F103 79466L302 855244109 883556102 907818108 "
           "911312106 91324P102 922908363 92826C839 931142103 ").split())
DEAR = {"084670108": 10000, "62944T105": 100}   # Berkshire Hathaway class A and NVR: dear enough to look like dollars either way


def unit(by):
    """What the list itself shows about its unit: "thousands", "dollars" or "" when it cannot show it."""
    held = [h for h in by.values() if not h["option"]] or list(by.values())   # some filers give an option's cost, not the value of its shares
    each = lambda stock: [h["value"] / h["amount"] for h in held if (h["unit"] == "SH") == stock and h["amount"] and h["value"]]
    votes = [h["value"] / h["amount"] >= DEAR.get(h["cusip"], 5) for h in held if h["unit"] == "SH" and h["amount"] and h["value"] and (h["cusip"] in SURE or h["cusip"] in DEAR)]
    if votes:
        share = sum(votes) / len(votes)
        return "dollars" if share >= 0.8 else "thousands" if share <= 0.2 else ""
    debt, stock = each(False), each(True)   # a bond is worth about its face value, so in thousands it shows about a thousandth of it
    if debt and sorted(debt)[len(debt) // 2] >= 0.1:
        return "dollars"
    return "thousands" if len(debt) > 1 and all(0.0002 < x < 0.003 for x in debt) and not any(x >= 5 for x in stock) else ""


def whole_dollars(by, sent=None, saved=False):
    """Lists sent before 3 January 2023 are in thousands, and some managers still file that way. Turn those into dollars and say so."""
    shows = unit(by)
    if shows == "thousands" or not shows and sent and sent < "2023-01-03":
        for h in by.values():
            h["value"] *= 1000
        return [("This list is in thousands of dollars: the prices in it are a thousandth of what they should be" if shows else "This list is read as thousands of dollars, because its date is before 2023, when the SEC changed the unit. Nothing in the list itself confirms that, so compare with the cover page") + ". The values are multiplied by 1,000 here. Weights and share counts do not change. Say this if you quote a dollar figure."]
    total, prices = sum(h["value"] for h in by.values()), sorted(h["value"] / h["amount"] for h in by.values() if h["unit"] == "SH" and h["amount"])
    if not shows and by and (prices and prices[len(prices) // 2] < 1 or total < (5e7 if saved else 2e7)):
        return [f"The unit is not certain. The values are shown as filed, {money(total)} in all. If the list is in thousands, the true total is {money(total * 1000)}. Lists sent before 3 January 2023 are in thousands, and most filers hold over $100 million. Compare with the cover page before you quote a dollar figure. For a saved file, --thousands multiplies."]
    return []


def add_rows(rows, r, kind):
    """A second filing for the same quarter. Never count a holding twice: the same line with the same count is a repeat."""
    key = lambda x: (x["cusip"], x["option"], x["unit"])
    have, counts = {}, {}
    for x in rows:
        have[key(x)] = have.get(key(x), 0) + x["amount"]
        counts.setdefault(key(x), set()).add(x["amount"])
    fresh = [x for x in r if key(x) not in have]
    known_lines = [x for x in r if key(x) in have]
    names = ", ".join(sorted({x["issuer"] for x in fresh})[:6])
    if not known_lines:
        return rows + r, f"a later filing added {len(r)} rows ({names}). They are included."
    changed = [x for x in known_lines if x["amount"] != have[key(x)] and x["amount"] not in counts[key(x)]]
    told = "; ".join(f"{x['issuer']} {x['class']}: {have[key(x)]:,.0f} first, {x['amount']:,.0f} in the later one" for x in changed[:6])
    again = len(known_lines) - len(changed)
    if "NEW HOLDINGS" not in kind.upper():
        return rows, (f"a later filing does not say whether it replaces or adds. {len(known_lines)} of its {len(r)} rows are for holdings already in the first table, so none of it is counted. "
                      "It may be a full replacement: open both, and use the later one if it is.")
    note = f"a later filing says it adds holdings. {len(fresh)} new rows are included" + (f" ({names})." if names else ".") + (f" {again} of its {len(r)} rows repeat a line exactly and are not counted again." if again else "")
    if changed and len({key(x) for x in known_lines}) <= 0.5 * len(have):
        rows, note = rows + changed, note + f" {len(changed)} of its rows add shares to a line already there, and are added to it: {told}."
    elif changed:
        note += f" It also covers most of the first table, so it may be a full replacement. These counts differ, and the first is used: {told}."
    return rows + fresh, note + " Open both filings before you quote one of these."


def load(cik, all_filings, q):
    mine = sorted((f for f in all_filings if f["quarter"] == q), key=lambda f: (f["filed"], f["accession"]))
    full = [f for f in mine if f["form"].startswith("13F-HR")]
    if not full:
        if mine:
            sys.exit(f"{q}: only a notice ({mine[-1]['form']}), so there are no holdings in it. They are in the lists of: {notice(cik, mine[-1])}.\nSource: {folder(cik, mine[-1]['accession'])}")
        have = sorted({f["quarter"] for f in all_filings})
        sys.exit(f"No 13F for {q}. On record: {have[0]} to {have[-1]}." if have else NONE)
    rows, notes, used, others = [], [], [], []
    for f in full:
        info, r, url = read_filing(cik, f)
        used.append({"form": f["form"], "filed": f["filed"], "url": url, "amendment": info["amendment"]})
        others = info["others"] or others
        got = sum(x["value"] for x in r)
        if info["listed_rows"] and info["listed_rows"] != len(r):
            notes.append(f"{f['accession']}: cover page says {info['listed_rows']} rows, the table has {len(r)}.")
        if info["listed_total"] and abs(got - info["listed_total"]) > max(2000, 0.001 * got):
            notes.append(f"{f['accession']}: cover page total ${info['listed_total']:,.0f} does not match the table, ${got:,.0f}.")
        if info["left_out"].lower() in ("true", "1", "y"):
            notes.append(f"{f['accession']}: the manager says some holdings were left out and sent to the SEC in confidence.")
        if "RESTATEMENT" in info["amendment"].upper():
            rows = r
            notes.append(f"{f['filed']}: an amendment replaced the first table. The replacement is used here.")
        elif not rows:
            rows = r
        else:
            rows, note = add_rows(rows, r, info["amendment"])
            notes.append(f"{f['filed']}: {note}")
    by = merge(rows)
    early = full[0]["filed"] < "2023-01-03"   # read_filing has multiplied these by 1,000
    if early and unit({k: dict(h, value=h["value"] / 1000) for k, h in by.items()}) == "dollars":
        for h in by.values():
            h["value"] /= 1000
        notes.append("Lists from before 2023 should be in thousands of dollars. The prices in this one show whole dollars, so it is read that way.")
    elif early and not unit(by):
        notes.append("Sent before 3 January 2023, so it is read as thousands of dollars and multiplied by 1,000. Nothing in the list itself confirms that. Compare with the cover page before you quote a dollar figure.")
    elif not early:
        notes += whole_dollars(by)
    period = full[0]["period"]
    return {"quarter": q, "period": period, "filed": full[0]["filed"], "sources": used, "notes": notes,
            "other_managers": others, "holdings": by}


def split(by):
    stock = [h for h in by.values() if not h["option"] and h["unit"] == "SH"]
    opts = [h for h in by.values() if h["option"]]
    debt = [h for h in by.values() if not h["option"] and h["unit"] != "SH"]
    return tuple(sorted(x, key=lambda h: -h["value"]) for x in (stock, opts, debt))


def money(v):
    a = abs(v)
    return f"${v / 1e9:,.2f}B" if a >= 1e9 else f"${v / 1e6:,.1f}M" if a >= 1e6 else f"${v:,.0f}"


def head(name, d):
    lag = (date.fromisoformat(d["filed"]) - date.fromisoformat(d["period"])).days
    print(f"\n{name}, {d['quarter']}: held on {d['period']}, made public {d['filed']} ({lag} days later)")
    for s in d["sources"]:
        print(f"  Source: {s['form']} filed {s['filed']}  {s['url']}")
    if d["other_managers"]:
        print("  Also covers: " + "; ".join(d["other_managers"]))
    for n in d["notes"]:
        print("  CHECK: " + n)


def show(name, d, top):
    head(name, d)
    stock, opts, debt = split(d["holdings"])
    total = sum(h["value"] for h in stock)
    print(f"\nShares: {len(stock)} positions worth {money(total)}. Weights below are of this total, options and bonds left out.\n")
    print(f"{'#':>3} {'Issuer':<32} {'Class':<16} {'Shares':>15} {'Value':>11} {'Weight':>7}")
    for i, h in enumerate(stock[:top], 1):
        print(f"{i:>3} {h['issuer'][:32]:<32} {h['class'][:16]:<16} {h['amount']:>15,.0f} {money(h['value']):>11} {h['value'] / total * 100 if total else 0:>6.1f}%")
    if len(stock) > top:
        rest = sum(h["value"] for h in stock[top:])
        print(f"    and {len(stock) - top} more, {money(rest)}, {rest / total * 100:.1f}%")
    if total:
        print(f"\nTop 5: {sum(h['value'] for h in stock[:5]) / total * 100:.1f}% of shares held. Top 10: {sum(h['value'] for h in stock[:10]) / total * 100:.1f}%.")
    if opts:
        print("\nOptions. The value is that of the shares under the option, NOT what was paid. A put is usually a bet against or a hedge.")
        for h in opts[:top]:
            print(f"    {h['option']:<5} {h['issuer'][:32]:<32} {h['class'][:12]:<12} {h['amount']:>15,.0f} shares under option {money(h['value']):>11}")
    if debt:
        print("\nBonds and notes (amount is face value in dollars)")
        for h in debt[:top]:
            print(f"    {h['issuer'][:32]:<32} {h['class'][:16]:<16} {h['amount']:>15,.0f} {money(h['value']):>11}")


SPLITS = (1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50)


TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splits.csv")
TABLE_FROM, TABLE_TO = "2024-01-01", "2026-09-30"


def known(d0, d1):
    """Splits and exchanged shares that took effect after the first list and by the second, or up to 50 days later:
    some filers already use the new count when they write the list."""
    if not os.path.exists(TABLE):
        return []
    with open(TABLE, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(l for l in fh if not l.startswith("#")))
    for r in rows:
        r["early"] = bool(d0 and d1) and r["effective"] > d1
    late = (date.fromisoformat(d1) + timedelta(50)).isoformat() if d1 else ""
    return sorted((r for r in rows if not (d0 and d1) or d0 < r["effective"] <= late), key=lambda r: r["effective"])


def in_words(r):
    f = float(r["shares_for_each_old_share"])
    if r["what"] == "exchange":
        return f"exchange of shares, {f:g} new for each old one,"
    return f"{f:g}-for-1 split" if f > 1 else f"1-for-{1 / f:.4g} reverse split" if f < 1 else "change of name or CUSIP"


def price(h):
    return h["value"] / h["amount"] if h["amount"] else 0


def restate(A, B, d0, d1):
    """Put the first list on the share count of the second. Returns the new first list and a note for each holding touched."""
    A, notes, made = {k: dict(h) for k, h in A.items()}, {}, set()
    for r in known(d0, d1):
        f, old = float(r["shares_for_each_old_share"]), r["old_cusip"]
        ids = set(old.split()) if old and r["what"] in ("exchange", "renamed") else {*old.split(), r["cusip"]}
        for k in [k for k in A if k[0] in ids and k[2] == "SH" and (k, r["effective"]) not in made]:
            to = (r["cusip"], k[1], k[2])
            if k in B and r["what"] in ("split", "reverse split"):
                to = k         # this filer still shows the old CUSIP in both lists
            if to not in B or (k != to and k in B) or not (price(A[k]) and price(B[to])):
                continue   # gone from the second list, or still under its old CUSIP: leave it as it was filed
            fell = price(A[k]) / price(B[to])      # a split by f makes the price fall by about f
            near = abs(math.log(fell / f)) < abs(math.log(fell)) if f != 1 else True
            grew = B[to]["amount"] / A[k]["amount"]
            if not near and abs(math.log(f)) > 1 and 0.7 <= grew / f <= 1.45:
                near = True                        # the dollar column can be wrong while the count is right
            if r["early"] and not 0.5 <= grew / f <= 2:
                continue
            if f != 1 and r["what"] != "exchange" and (not near or ((r["early"] or not d1) and not 0.7 <= fell / f <= 1.45)):
                if not near and d1 and not r["early"]:
                    notes[to] = ("said", f"{in_words(r)} on {r['effective']}, but the price per share suggests both lists already use the new count. Nothing was changed. {r['source']}")
                continue
            if r["early"] and f == 1:
                continue
            if not (d0 and d1):
                if f != 1:
                    notes[to] = ("ask", (notes[to][1] + ". Or: " if to in notes else "") + f"a {in_words(r)} took effect on {r['effective']} ({r['source']}). If that day is between the two lists, run this again with --dates")
                continue
            h = A.pop(k)
            was, h["amount"] = h["amount"], h["amount"] * f
            moved = f" CUSIP {k[0]} became {to[0]}." if k[0] != to[0] else ""
            line = f"{in_words(r)} on {r['effective']}{', and this list already uses the new count' if r['early'] else ''}.{moved}" + (f" {was:,.0f} shares as filed are {h['amount']:,.0f} on the new count. The change shown is after this." if f != 1 else "") + f" {r['source']}"
            if to in A:
                A[to]["amount"] += h["amount"]
                A[to]["value"] += h["value"]
            else:
                A[to] = dict(h, cusip=to[0])
            made.add((to, r["effective"]))
            notes[to] = ("done", (notes[to][1] + " Also: " if to in notes and notes[to][0] == "done" else "") + line)
    return A, notes


def big_move(p):
    return p >= 1.8 or p <= 1 / 1.8


def pair_up(out):
    """A company that moved, merged or took a new name comes back under a new number. Do not let that read as a purchase."""
    line = [o for o in out if not o["option"] and o["unit"] == "SH"]
    words = {o["cusip"]: re.findall(r"[A-Z0-9]+", o["issuer"].upper()) or [""] for o in line}
    start = lambda o: "".join(words[o["cusip"]])[:10]
    many, left = {}, {}   # a fund family has many lines under one name, so its name proves little
    for o in line:
        many[start(o)] = many.get(start(o), 0) + 1
    for g in line:
        if g["change"] == "Gone" and g["before"]:
            for k in {start(g), words[g["cusip"]][0], g["before"]}:
                left.setdefault(k, []).append(g)
    plain = lambda o: re.sub(r"[^A-Z0-9]", "", o["class"].upper())
    family = lambda o: many[start(o)] > 4 or re.search(r"\b(ETFS?|FUNDS?|FDS?|ISHARES|SPDR|VANGUARD|INVESCO|PROSHARES|DIREXION|WISDOMTREE|PORTFOLIOS|EXCHANGE.TRA\w*|(TR|TRUST|SER|SERIES)( [IVX0-9]+)?$)", o["issuer"].upper().strip())
    legal = {"INC", "LTD", "PLC", "CORP", "CORPORATION", "CO", "COMPANY", "NEW", "HOLDINGS", "HLDGS", "HLDG", "GROUP", "GRP", "LP", "LLC", "SA", "NV", "AG", "SE", "DEL", "THE"}

    def one_name(o, g):
        """The same company name, but for its legal ending or where the filing cut it short."""
        x, y = sorted(("".join(w for w in words[i["cusip"]] if w not in legal) for i in (o, g)), key=len)
        return bool(x) and y.startswith(x) and not re.fullmatch("[IVX0-9]+", y[len(x):]) and (y == x or len(x) >= 12)

    def paper(o):
        """What kind of share it is: class A, class B, a warrant, a unit. Two kinds are two holdings."""
        c = o["class"].upper()
        letter = re.search(r"\bCL(?:ASS)? ?([A-Z])\b", c)
        return ("warrant" if re.search(r"\*W|\bWTS?\b|WARRANT|W EXP", c) else "unit" if re.search(r"\bUNITS?\b", c) else "share"), letter[1] if letter else ""
    two_kinds = lambda o, g: paper(o)[0] != paper(g)[0] or "" not in (paper(o)[1], paper(g)[1]) and paper(o)[1] != paper(g)[1]
    fresh = sum(1 for o in line if o["change"] == "New")
    gone = sum(1 for g in line if g["change"] == "Gone")
    odd = lambda o: o["after"] % 100 != 0 and fresh * gone <= 0.05 * o["after"]   # in a long list two counts often match by chance
    used = set()
    for o in sorted((o for o in line if o["change"] == "New" and o["after"]), key=lambda o: -o["value_after"]):
        best = None
        for k in (start(o), words[o["cusip"]][0], o["after"]):
            for g in left.get(k, []):
                if g["cusip"] in used:
                    continue
                near = abs(o["after"] / g["before"] - 1)
                price = (o["value_after"] / o["after"]) / (g["value_before"] / g["before"]) if g["value_before"] else 0
                close = near <= 0.05 and 0.6 <= price <= 1.6
                if k == o["after"]:
                    fits, why = close and odd(o), "count"   # a different name, but the very same odd number of shares
                else:
                    fits, why = close and (k == start(g) or near <= 0.02 and len(k) > 3) or k == start(o) == start(g) and many[k] <= 4 and one_name(o, g), "name" if start(o) == start(g) else "word"
                if fits and two_kinds(o, g):
                    fits = False
                if fits and (family(o) or family(g)) and (plain(o), words[o["cusip"]]) != (plain(g), words[g["cusip"]]) and not (near == 0 and close and odd(o)):
                    fits = False   # one fund family, two funds
                if fits and (best is None or near < best[0]):
                    best = (near, g, why, close)
        if not best:
            continue
        near, g, why, close = best
        used.add(g["cusip"])
        if near == 0 and why == "name" and close:
            o.update(change="Same", before=g["before"], percent=0.0, value_before=g["value_before"], trade=0, note=f"same count, new CUSIP (was {g['cusip']}). A renamed or exchanged share, counted as unchanged")
            g["change"] = "Renamed"
        else:
            o["note"] = (f"{g['issuer']} left the list with {'exactly as many' if near == 0 else format(g['before'], ',.0f')} shares (CUSIP {g['cusip']}). "
                         + ("Almost the same number, so this is very likely the same holding under a new name or number. " if close and why == "name" else "") + "It may be a renamed or exchanged share, not a purchase. Look it up")
            g["note"] = f"see the new line for {o['issuer']}. This may not be a sale"
    # a company's bonds left and its shares arrived: often the bonds were turned into shares
    letters = lambda o: re.sub(r"[^A-Z0-9]", "", o["issuer"].upper())[:10]
    bonds = {letters(o): o for o in out if o["unit"] != "SH" and not o["option"] and o["change"] in ("Gone", "Fewer")}
    for o in line:
        g = bonds.get(letters(o))
        if g and o["change"] in ("New", "More") and not o["note"]:
            o["note"] = f"bonds of the same company fell from ${g['before']:,.0f} to ${g['after']:,.0f} of face value (CUSIP {g['cusip']}). The shares may have come from the bonds, not from a purchase"
            g["note"] = "see the share line for the same company. The bonds may have been turned into shares"


def compare(name, a, b, top):
    head(name, a)
    head(name, dict(b, other_managers=[] if a["other_managers"] == b["other_managers"] else b["other_managers"]))
    d0, d1 = a.get("day", a["period"]), b.get("day", b["period"])
    B = b["holdings"]
    A, told = restate(a["holdings"], B, d0, d1)
    ta = sum(h["value"] for h in split(A)[0])
    tb = sum(h["value"] for h in split(B)[0])
    out = []
    who = lambda k: ((B.get(k) or A[k])["issuer"], *k)   # by name, CUSIP, put or call: lines of equal size keep this order, so the same two files always print the same text
    for k in sorted(set(A) | set(B), key=who):
        x, y = A.get(k), B.get(k)
        ref = y or x
        s0, s1 = (x or {}).get("amount", 0), (y or {}).get("amount", 0)
        v0, v1 = (x or {}).get("value", 0), (y or {}).get("value", 0)
        kind = "New" if not x else "Gone" if not y else "Same" if s0 == s1 else "More" if s1 > s0 else "Fewer"
        flag = ""
        how, said = told.get(k, ("", ""))
        if how == "ask":
            kind, flag = "Split?", said
        elif x and y and s0 and s1 and v0 and v1 and ref["unit"] == "SH":
            r, p = s1 / s0, (v0 / s0) / (v1 / s1)  # share count up by r, price down by p
            up = r >= 1
            R, P = (r, p) if up else (1 / r, 1 / p)
            fits = [n for n in SPLITS if 0.6 <= R / n <= 1.7 and 0.65 <= P / n <= 1.5]
            inside = d0 and d1 and TABLE_FROM <= d0 and d1 <= TABLE_TO
            alike = R >= 1.8 and P >= 1.8 and 0.7 <= R / P <= 1.45
            if R >= 1.4 and P >= 1.4 and fits and (alike or not inside):
                kind = kind if ref["option"] else "Split?"
                each = [f"{n:g}-for-1 leaves shares {(R / n - 1) * 100:+.1f}%" if up else f"1-for-{n:g} leaves shares {(n / R - 1) * 100:+.1f}%" for n in fits]
                flag = f"shares {'x' if up else '/'}{R:.2f} while the price went {'/' if up else 'x'}{P:.2f}. This is a {'' if up else 'reverse '}split or a trade after a price move, and the two lists cannot show which. It is not in the split list, which does not hold every split. Look it up. If it is a split, do not pick the closest fit: " + "; ".join(each)
            elif big_move(p):
                flag = (f"even after that split the price per share went from ${v0 / s0:,.2f} to ${v1 / s1:,.2f}. That is a fall or rise in price, unless there was a second split" if how == "done"
                        else "the share count did not change, but the price per share moved a great deal and the split list has nothing for it. If there was a split, the holding did change" if s0 == s1
                        else "the price per share moved a great deal, and the split list has nothing for it. Look for a split before calling this a trade")
        out.append({"issuer": ref["issuer"], "class": ref["class"], "cusip": ref["cusip"], "option": ref["option"], "unit": ref["unit"],
                    "change": kind, "before": s0, "after": s1, "percent": (s1 / s0 - 1) * 100 if s0 else None,
                    "value_before": v0, "value_after": v1, "note": flag, "split": said if how in ("done", "said") else "",
                    # size of the trade at the later quarter-end price, or the earlier one if the position is gone
                    "trade": abs(s1 - s0) * ((v1 / s1) if s1 else (v0 / s0) if s0 else 0)})
    pair_up(out)
    out = sorted((o for o in out if o["change"] != "Renamed"), key=lambda o: -o["trade"])
    eq = [o for o in out if not o["option"] and o["unit"] == "SH"]
    print(f"\nShares held: {money(ta)} on {a['period']}, {money(tb)} on {b['period']}. Part of any change is price, so the table counts shares.")
    n = {k: sum(o["change"] == k for o in eq) for k in ("New", "More", "Fewer", "Gone", "Split?", "Same")}
    print(f"COUNT, stock lines: {sum(1 for o in eq if o['before'])} before, {sum(1 for o in eq if o['after'])} after. {n['New']} new to the list, {n['More']} with more shares, {n['Fewer']} with fewer, {n['Gone']} off the list, {n['Same']} unchanged"
          + (f", {n['Split?']} to settle (split?)." if n["Split?"] else ".") + " Use these counts. A company with two share classes is two lines.")
    alike = [o for o in eq if o["change"] == "New" and "very likely the same holding" in o["note"]]
    if alike:
        print(f"CHECK: {len(alike)} of the {n['New']} new and {len(alike)} of the {n['Gone']} off the list look like the same holding under a new name or number: " + ", ".join(o["issuer"].strip() for o in alike[:6]) + ". Do not call them purchases or sales.")
    for w, d, t in (("first", A, ta), ("second", B, tb)):
        st, op, _ = split(d)
        if st and t:
            print(f"Largest in the {w}: " + "; ".join(f"{i}. {h['issuer'][:26].strip()} ({h['class'][:14].strip()}) {money(h['value'])}, {h['value'] / t * 100:.1f}%" for i, h in enumerate(st[:5], 1))
                  + f". Shares {money(t)}" + (f", and options over another {money(sum(h['value'] for h in op))} of shares." if op else "."))
    if d0 and d1 and (d1 > TABLE_TO or d0 < TABLE_FROM):
        print(f"CHECK: the split table runs from {TABLE_FROM} to {TABLE_TO}. A split outside those days is not in it.")
    # what the list would be worth had nobody touched it: shares of the first quarter at the later price
    kept = [o for o in eq if o["before"] and o["after"] and o["change"] != "Split?"]
    drift = sum(o["value_after"] / o["after"] * o["before"] - o["value_before"] for o in kept)
    print(f"Price alone moved the lines held in both quarters by {'+' if drift >= 0 else '-'}{money(abs(drift))}{' (splits left out)' if n['Split?'] else ''}. The rest of the change is in the number of shares reported{', and in lines that came back under a new name or number' if alike else ''}.\n")
    for kind, title in (("New", "New to the list"), ("More", "More shares reported"), ("Fewer", "Fewer shares reported"), ("Gone", "Off the list"), ("Split?", "To settle: split?")):
        rows = [o for o in eq if o["change"] == kind]
        if not rows:
            continue
        print(f"{title} ({len(rows)}), biggest first. Dollars: size of the change at the {'earlier' if kind == 'Gone' else 'later'} quarter-end price")
        for o in rows[:top]:
            pc = "" if o["percent"] is None or kind == "Gone" else "tiny before" if o["percent"] > 1000 and kind == "More" else f"{o['percent']:+.1f}%"
            w = f"{o['value_after'] / tb * 100:.1f}% now" if tb and o["after"] else f"was {o['value_before'] / ta * 100:.1f}%" if ta else ""
            print(f"    {o['issuer'][:32]:<32} {o['class'][:12]:<12} {o['before']:>14,.0f} -> {o['after']:>14,.0f} {pc:>9}  {w:<11} about {money(o['trade'])}")
            if o["split"]:
                print(f"        SPLIT: {o['split']}")
            if o["note"]:
                print(f"        CHECK: {o['note']}")
        if len(rows) > top:
            print(f"    and {len(rows) - top} more")
    same = sorted((o for o in eq if o["change"] == "Same"), key=lambda o: -o["value_after"])
    print(f"Unchanged ({len(same)})" + (", biggest first: " + "; ".join(f"{o['issuer'][:24].strip()} ({o['class'][:14].strip()}) {o['before']:,.0f} shares, {money(o['value_after'])}, {o['value_after'] / tb * 100:.1f}%" for o in same[:len(same) if len(same) <= 12 else 6]) + (f"; and {len(same) - 6} more" if len(same) > 12 else "") if same and tb else ""))
    for o in same:
        if o["split"]:
            print(f"        SPLIT: {o['issuer']}: {o['split']}")
        if o["note"]:
            print(f"        {o['issuer']}: {o['note']}")
    op = [o for o in out if o["option"]]
    if op:
        print("\nOptions. The dollars are the value of the SHARES under the option. The filing does not show what was paid, the strike or the end date")
        for o in op[:top]:
            print(f"    {({'Gone': 'Off list', 'New': 'New'}).get(o['change'], o['change']):<8} {o['option']:<5} {o['issuer'][:32]:<32} {o['class'][:12]:<12} {o['before']:>14,.0f} -> {o['after']:>14,.0f}   {money(o['value_after'] or o['value_before'])} of shares{'' if o['after'] else ' at the earlier date'}")
            if o["split"]:
                print(f"        SPLIT: {o['split']}")
            if o["note"]:
                print(f"        CHECK: {o['note']}")
        if len(op) > top:
            print(f"    and {len(op) - top} more")
    debt = [o for o in out if not o["option"] and o["unit"] != "SH"]
    if debt:
        w0, w1 = (sum(o[k] for o in debt) for k in ("value_before", "value_after"))
        print(f"\nBonds and notes, not in any figure above: {sum(1 for o in debt if o['before'])} lines worth {money(w0)} before, {sum(1 for o in debt if o['after'])} worth {money(w1)} after. Amounts are face value in dollars")
        moved = [o for o in debt if o["change"] != "Same"]
        for o in moved[:top]:
            print(f"    {({'Gone': 'Off list'}).get(o['change'], o['change']):<8} {o['issuer'][:32]:<32} {o['class'][:16]:<16} {o['before']:>14,.0f} -> {o['after']:>14,.0f}   {money(o['value_after'] or o['value_before'])}{'' if o['after'] else ' at the earlier date'}")
            if o["note"]:
                print(f"        CHECK: {o['note']}")
        if len(moved) > top:
            print(f"    and {len(moved) - top} more that changed")
        if len(debt) > len(moved):
            print(f"    {len(debt) - len(moved)} unchanged")
    print("\nDollar sizes use the quarter-end price. Two lists show a change in what was reported. They do not show a trade, a price paid or a day.\nWORDS: write \"reported 22% fewer shares\", not \"sold\", \"trimmed\" or \"dumped\". Say once that a sale is the usual reason.")
    return out


NONE = "This company or person has filed no list of holdings on Form 13F, so there is nothing to read here. Check the CIK: a company's own number is not that of a fund that owns it."


def notice(cik, f):
    """A notice (13F-NT) has no holdings. It names the managers who report them."""
    cover = parse_xml(get(folder(cik, f["accession"]) + "primary_doc.xml"))
    who = [f"{text(m, 'name')} (CIK {int(text(m, 'cik'))})" if text(m, "cik").isdigit() else text(m, "name") for m in cover.iter() if tag(m) == "otherManager"]
    who = [w for w in who if w]
    more = (f". These are {len(who)} separate lists, and none is the whole firm. Run find with the firm's first word to see which is largest, and start there. Open every one before you say who holds the most, what the firm holds or changed in all, or that a figure the reader gave is wrong. "
            "If you do not open them all, name the ones you did not open and claim nothing about them") if len(who) > 1 else ""
    return ("; ".join(who) or "not named in the notice") + more


def stale(cik, fs):
    """What a reader must know before taking the newest list as current."""
    hr = max((f["quarter"] for f in fs if f["form"].startswith("13F-HR")), default="")
    later = sorted((f for f in fs if f["form"].startswith("13F-NT") and f["quarter"] > hr), key=lambda f: f["quarter"])
    if hr and later:
        return [f"this is NOT current. Since {later[0]['quarter']} this manager files only notices, the latest for {later[-1]['quarter']}. "
                f"Its holdings are now in the lists of: {notice(cik, later[-1])}. The CIK numbers above work with show and compare."]
    end = max((f["period"] for f in fs if f["form"].startswith("13F-HR")), default="")
    days = (date.today() - date.fromisoformat(end)).days if end else 0
    return [f"the newest list is for {end}, {days} days ago, and a newer one should be out by now. The firm may have stopped filing. Say so first."] if days > 230 else []


def latest(fs, n):
    qs = sorted({f["quarter"] for f in fs if f["form"].startswith("13F-HR")})
    if len(qs) < n:
        sys.exit(f"Only {len(qs)} quarter(s) with holdings on record." if qs else NONE)
    return qs[-n:]


def search(name):
    hits = {}
    for form in ("13F-HR", "13F-NT"):   # lists of holdings, then notices that another manager reports them
        q = urllib.parse.urlencode({"action": "getcompany", "company": name, "type": form, "count": 40, "output": "atom"})
        raw = get("https://www.sec.gov/cgi-bin/browse-edgar?" + q).decode("utf-8", "replace")
        only = re.search(r"<conformed-name>([^<]+)", raw)  # one match: the page is that firm's own feed
        if only:
            hits.setdefault(int(re.search(r"<cik>(\d+)", raw).group(1)), clean(only.group(1)))
        else:
            for e in re.findall(r"<company-info>(.*?)</company-info>", raw, re.S):
                c, t = re.search(r"<cik>(\d+)", e), re.search(r"<name>([^<]+)", e)
                if c and t:
                    hits.setdefault(int(c.group(1)), clean(t.group(1)))
    return list(hits.items())


def cover_total(cik, f):
    """The total on the cover page of one list, or 0 when it cannot be read."""
    try:
        return num(text(parse_xml(get(folder(cik, f["accession"]) + "primary_doc.xml")), "tableValueTotal")) * (1000 if f["filed"] < "2023-01-03" else 1)
    except Refused:
        raise
    except (SystemExit, ET.ParseError):
        return 0


def find(name):
    hits, first = search(name), name.split()[0]
    if not hits and first != name and len(first) > 3:
        hits = search(first)   # the SEC's search misses some full names
        if hits:
            print(f"The SEC's search has nothing for \"{name}\". These filers' names start with \"{first}\":")
    found = []
    for c, n in hits[:20]:
        size = 0
        try:
            nm, fs = filings(c)
            hr = [f for f in fs if f["form"].startswith("13F-HR")]
            line = f"{len(hr)} reports, latest {max(f['quarter'] for f in hr)}" if hr else "no holdings reports"
            nt = [f["quarter"] for f in fs if f["form"].startswith("13F-NT")]
            if nt and max(nt) > max((f["quarter"] for f in hr), default=""):
                line = (line + ", then " if hr else "") + f"only notices, latest {max(nt)}: others report its holdings"
            elif hr and len(hits) > 1:
                size = cover_total(c, max((f for f in hr if f["form"] == "13F-HR"), key=lambda f: (f["quarter"], f["filed"]), default=hr[0]))
                line += f", {money(size)}" if size else ", size not read"
        except Refused:
            raise
        except SystemExit as e:
            nm, line = n, f"({e})"
        found.append((size, c, nm, line))
    for size, c, nm, line in sorted(found, key=lambda x: -x[0]):
        print(f"{int(c):>10}  {nm:<44} {line}")
    if len(hits) > 20:
        print("More matches. Use a longer name.")
    now = sum(1 for f in found if ", then only notices" not in f[3] and not f[3].startswith(("only notices", "no holdings")))
    if len(hits) > 1 and now < 2:
        print("Only one of these reports holdings." if now else "None of these reports holdings now.")
    elif len(hits) > 1:
        print("These are separate filers, largest first. Some may only share the name, so check before you treat them as one firm. Sizes are from the cover page of the newest list, as filed: options count at the full value of the shares, and a total under $100M may be in thousands of dollars. One marked \"size not read\" may be large too. "
              "If the reader asked about the whole firm, start with the largest, not the best-known name. Where a firm has several lists, one is not all of it. Say which you opened and which you did not.")
    if not hits:
        print(f"The SEC's search found no 13F filer whose name starts with \"{name}\". That does not prove there is none: try the first word alone.\nFilers use the firm's legal name (Duquesne Family Office, not Druckenmiller).\nFull-text search by person: https://www.sec.gov/edgar/search/")


def saved_tables(where=None):
    """The 13F tables already saved here, so nobody is asked for a contact that is not needed."""
    out, own = [], os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    if where is None:                                        # called from inside the skill's own folder: look where the reader was before that
        where = "."; back = os.environ.get("OLDPWD", "")
        if (os.path.realpath(where) + os.sep).startswith(own + os.sep) and os.path.isdir(back): where = back
    for f in sorted(os.listdir(where)):
        p = os.path.join(where, f)
        if f.lower().endswith((".xml", ".txt", ".htm", ".html")) and os.path.isfile(p):
            with open(p, encoding="utf-8", errors="replace") as h:
                if re.search(r"<(\w+:)?informationTable\b", h.read(20000), re.I): out.append(plain(f if where == "." else p))
    return out


ENDS = ("03-31", "06-30", "09-30", "12-31")


def plain(path):
    """A file name as one line of letters a reader can see. Somebody else may have chosen it."""
    return " ".join("".join(c if c.isprintable() else " " for c in path).split())


def day_named(name):
    """The day in a file name, if it can only mean one, and a line on each day that was not used. A 13F is always for the
    last day of a quarter. Any other day is the day of filing or of saving, or part of a name."""
    found, said = set(), []
    for y, m, d in re.findall(r"(?<![0-9])(20[0-9]{2})[-_]?([0-9]{2})[-_]?([0-9]{2})(?![0-9])", name):
        try:
            day = date(int(y), int(m), int(d)).isoformat()
        except ValueError:
            continue
        if day[5:] in ENDS:
            found.add(day)
        elif day not in " ".join(said):
            said.append(f"{day} is not the end of a quarter, so it was not used.")
    found |= {f"{y}-{ENDS[int(q) - 1]}" for y, q in re.findall(r"(?<![0-9])(?=(20[0-9]{2})[-_ ]?[Qq]([1-4])(?![0-9]))", name)}
    found |= {f"{y}-{ENDS[int(q) - 1]}" for q, y in re.findall(r"(?=[Qq]([1-4])[-_ ]?(20[0-9]{2})(?![0-9]))", name)}
    if len(found) > 1:
        said.append("The name fits more than one quarter, so none was used.")
    elif found and max(found) > date.today().isoformat():
        said.append(f"{max(found)} is still to come, so it was not used.")
    else:
        return (found.pop() if found else None), said
    return None, said


def day_inside(raw):
    """The report day, where the file itself gives it. An information table on its own does not."""
    found = set()
    for s in re.findall(rb"<(?:[A-Za-z_][A-Za-z0-9_.-]*:)?(?:periodOfReport|reportCalendarOrQuarter)>[ \t\r\n]*([0-9/-]+)", raw):
        m = re.fullmatch(r"([0-9]{2})[-/]([0-9]{2})[-/](20[0-9]{2})|(20[0-9]{2})-([0-9]{2})-([0-9]{2})", s.decode())
        found.add(m and (f"{m[3]}-{m[1]}-{m[2]}" if m[3] else m[0]))
    day = found.pop() if len(found) == 1 else None
    return day if day and day[5:] in ENDS and day <= date.today().isoformat() else None


def one_day(s):
    """A day for --dates. The order of the two tables hangs on it, so only a real day will do."""
    m = re.fullmatch(r"(\d{4})-(\d\d?)-(\d\d?)", s.strip())
    try:
        day = date(*map(int, m.groups())).isoformat()
        if day[5:] not in ENDS:
            raise argparse.ArgumentTypeError(f"{day} is not the last day of a quarter, and a 13F always is. It may be the day of filing. The day held is on the cover page")
        if day > date.today().isoformat():
            raise argparse.ArgumentTypeError(f"{day} is still to come, so no list can be from that day")
        return day
    except (AttributeError, ValueError):
        raise argparse.ArgumentTypeError(f"{s!r} is not a day. Write it as 2026-06-30")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", nargs="?", choices=["find", "list", "show", "compare", "file"])
    p.add_argument("args", nargs="*")
    p.add_argument("--contact", metavar="EMAIL", help="only one the reader gave for this")
    p.add_argument("--who", action="store_true", help="show the saved contact. Sends nothing")
    p.add_argument("--forget", action="store_true", help="remove the kept contact")
    p.add_argument("--dates", nargs=2, type=one_day, metavar=("FIRST", "SECOND"), help="the day each saved table was held, not filed, as 2026-06-30")
    p.add_argument("--keep-order", action="store_true", help="with two saved tables: take the first as the older one, whatever the dates say. Also for a filing and its amendment for the same quarter")
    p.add_argument("--top", type=int, default=25)
    p.add_argument("--json", action="store_true")
    p.add_argument("--thousands", action="store_true")
    o = p.parse_args()
    if o.who:
        here = saved_tables()
        if here: print("13F tables in this folder: " + ", ".join(here) + "\nIf two of them are the lists the reader asked about, run: file OLDER NEWER. That needs no internet and no contact, so do not ask for one.\n")
        who = open(KEEP).read().strip() if os.path.exists(KEEP) else ""
        return print(f"Saved contact: {who}\nIn {KEEP}. Before the first request, tell the reader this one will be sent to sec.gov, and offer to change it (--contact) or delete it (--forget)." if who else ASK)
    if o.forget:
        if os.path.exists(KEEP):
            os.remove(KEEP)
        return print("No contact is kept now.")
    if o.contact:
        keep_contact(o.contact)
        return
    if not (o.command and o.args):
        p.error("say what to look up")
    a = o.args
    if o.command == "find":
        return find(" ".join(a))
    if o.command == "file":
        def saved(path, given=None):
            with open(path, "rb") as fh:
                raw = fh.read()
            by = merge(parse_table(raw, o.thousands))
            if not by:
                sys.exit(f"No holdings found in {plain(path)}. It should be the file marked INFORMATION TABLE, in XML.")
            day = date.today().isoformat()
            held, said = day_named(plain(os.path.basename(path)))
            if given:
                held, said = given, []
            inside = day_inside(raw)
            if inside:
                held, said = inside, [f"The file itself gives {inside} as the day held, so that was used."]
            sent = held if held and held < "2022-10-01" else None   # a list held on 31 December 2022 was sent in 2023, in dollars
            notes = (["You said this list is in thousands, but its prices only make sense in dollars. Leave out --thousands."] if unit({k: dict(h, value=h["value"] / 1000) for k, h in by.items()}) == "dollars" else []) if o.thousands else whole_dollars(by, sent, True)
            return {"quarter": os.path.basename(path), "period": day, "day": held, "filed": day, "sources": [], "other_managers": [], "notes": notes, "holdings": by, "said": said}
        if len(a) > 2:
            sys.exit("file takes one or two saved tables. Run it again for each pair.")
        if len(a) > 1:
            import contextlib, io
            x, y = map(saved, a, o.dates or (None, None))
            a = [plain(f) for f in a]
            turned = older = hidden = ""
            unknown = "The dates are not known, so no split was taken out. Find both on the cover pages and add --dates."
            if o.keep_order:
                turned = f"The order was kept as given. The older list is {a[0]}."
                if x["day"] and y["day"] and x["day"] >= y["day"]:
                    unknown = ("Both files have the same date" if x["day"] == y["day"] else "The two dates say the opposite of this order") + ", so no split was taken out. Check both on the cover pages."
                    x["day"] = y["day"] = None
            elif not (x["day"] and y["day"]):
                older = f" Taken as the older list: {a[0]}. If the other file is older, change the order of the two files."
            elif x["day"] == y["day"]:
                sys.exit(f"The files {a[0]} and {a[1]} are both dated {x['day']}, so there is nothing to compare over time. Give two lists from different days. If a date is wrong, correct it in the file name or add --dates. To set a filing beside its amendment, add --keep-order.")
            elif x["day"] > y["day"]:
                a, x, y = [a[1], a[0]], y, x
                turned = f"By their dates, the newer file was given first, so the two were swapped. The older list is {a[0]}."
            if not (x["day"] and y["day"]) and not unknown.startswith("Both"):
                hidden = "CHECK: a split can hide in these numbers and look like a purchase or a sale. Do not quote a change in shares until both days are known."
            said = [f"File {f}: {s}" for f, d in zip(a, (x, y)) for s in d["said"]] + ([hidden] if hidden else [])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rows = compare("Saved table", x, y, o.top)
            if o.json:
                if turned or older:
                    print(turned or older.strip(), file=sys.stderr)
                if not (x["day"] and y["day"]):
                    print(unknown, file=sys.stderr)
                for s in said:
                    print(s, file=sys.stderr)
                for f, d in zip(a, (x, y)):
                    for n in d["notes"]:
                        print(f"CHECK: {f}: {n}", file=sys.stderr)
                return print(json.dumps(rows, indent=1))
            if turned:
                print(turned)
            print(f"Read from two files: {a[0]}, then {a[1]}. " + (f"Taken as held on {x['day']} and {y['day']}. Check both on the cover pages." if x["day"] and y["day"] else unknown + older))
            for s in said:
                print(s)
            for f, d in zip(a, (x, y)):
                for n in d["notes"]:
                    print(f"CHECK: {f}: {n}")
            body = out.getvalue().split("Shares held: ", 1)[1]
            return print("\nShares held: " + body.replace(f" on {x['period']}", " in the first", 1).replace(f" on {y['period']}", " in the second", 1))
        d = saved(a[0])
        by = d["holdings"]
        if o.json:
            for n in d["notes"]:
                print("CHECK: " + n, file=sys.stderr)
            return print(json.dumps(list(by.values()), indent=1))
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            show(plain(a[0]), d, o.top)
        print(f"Read from {plain(a[0])}. Take the date from the cover page.")
        for n in d["notes"]:
            print("CHECK: " + n)
        return print("\nShares: " + out.getvalue().split("Shares: ", 1)[1])
    if len(a) > (3 if o.command == "compare" else 2):
        sys.exit("compare takes two quarters at most, and show takes one. Run it again for each pair.")
    name, fs = filings(a[0])
    if o.command == "list":
        print(name)
        for f in fs:
            print(f"  {f['quarter']}  {f['form']:<9} filed {f['filed']}  {folder(a[0], f['accession'])}")
        return
    if o.command == "show":
        d = load(a[0], fs, a[1].upper() if len(a) > 1 else latest(fs, 1)[0])
        if len(a) < 2:
            d["notes"] = stale(a[0], fs) + d["notes"]
        if o.json:
            d["holdings"] = [h for part in split(d["holdings"]) for h in part]
            return print(json.dumps({"manager": name, **d}, indent=1))
        return show(name, d, o.top)
    if len(a) == 2:   # one quarter: that one, and the last list before it
        have = sorted({f["quarter"] for f in fs if f["form"].startswith("13F-HR") and f["quarter"] <= a[1].upper()})
        if len(have) < 2 or have[-1] != a[1].upper():
            sys.exit(f"No list of holdings for {a[1].upper()} with an earlier one to compare it to. Run `list {a[0]}` to see what is there.")
        a = [a[0], *have[-2:]]
    qs = [q.upper() for q in a[1:3]] if len(a) > 2 else latest(fs, 2)
    qs.sort()
    x, y = load(a[0], fs, qs[0]), load(a[0], fs, qs[1])
    if len(a) < 3:
        y["notes"] = stale(a[0], fs) + y["notes"]
    if o.json:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            rows = compare(name, x, y, o.top)
        for d in (x, y):
            d.pop("holdings")
        return print(json.dumps({"manager": name, "before": x, "after": y, "changes": rows}, indent=1))
    compare(name, x, y, o.top)


if __name__ == "__main__":
    main()
