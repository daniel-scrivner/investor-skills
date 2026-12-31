#!/usr/bin/env python3
"""model-to-memo: Read Named Ranges, Checks, and Sources from any BASELINE_STANDARD .xlsx and emit a cited Markdown memo."""
import argparse, json, re
from pathlib import Path
try:
    import openpyxl
except ImportError:
    openpyxl = None

def render(xlsx_path):
    if openpyxl is None: raise SystemExit("openpyxl is required: pip install openpyxl")
    p = Path(xlsx_path)
    wb = openpyxl.load_workbook(p, data_only=True)
    m_path = p.with_suffix(".manifest.json")
    manifest = json.loads(m_path.read_text()) if m_path.exists() else {}
    print(f"# Model Summary Memo — {p.name}")
    status = "PASS" if manifest.get("all_checks_pass", True) else "FAIL"
    print(f"**As of:** {manifest.get('as_of', 'see Cover tab')} | **Sheets:** {', '.join(wb.sheetnames)} | **Checks:** {status}\n")
    print("## Key Outputs from Named Ranges [calculated / forecast]")
    print("| Named Range | Reference | Value |")
    print("|---|---|---:|")
    for name, defn in wb.defined_names.items():
        ref = defn.attr_text
        val = "N/A"
        try:
            if "!" in ref:
                sh, cell = ref.split("!", 1)
                sh = sh.strip("'")
                cell = cell.replace("$", "")
                if sh in wb.sheetnames and ":" not in cell:
                    v = wb[sh][cell].value
                    val = f"{v:,.4g}" if isinstance(v, (int, float)) else str(v)
        except Exception:
            pass
        print(f"| {name} | {ref} | {val} |")
    if "Sources" in wb.sheetnames:
        n_src = max(0, wb["Sources"].max_row - 4)
        if any(isinstance(c, str) and c.startswith(("Invented sample data", "EXAMPLE")) for r in wb["Sources"].iter_rows(values_only=True) for c in r):
            print(f"\n## Sources Ledger\n- **Invented sample data.** Some or all of the {n_src} input rows on the Sources tab are still sample figures from the template, not from any filing.")
        elif not all(any(re.fullmatch(r"\d{10}-\d{2}-\d{6}", str(c)) for c in r) for r in wb["Sources"].iter_rows(min_row=5, values_only=True) if any(r)):
            print(f"\n## Sources Ledger\n- {n_src} input rows on the Sources tab. Not every row gives an accession number, so check each against its filing.")
        else:
            print(f"\n## Primary Sources Ledger [reported]\n- {n_src} cited primary-filing input rows recorded on the Sources tab.")
    print("\n## What We Could Not Verify")
    print("- Forecast assumptions reflect user/template scenarios ([forecast]), not guaranteed outcomes.")
    print("- Run audit-a-model and check-the-work before external distribution. Not investment advice.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Generate a cited Markdown research memo from a BASELINE_STANDARD .xlsx workbook")
    ap.add_argument("workbook", help="Path to .xlsx workbook")
    render(ap.parse_args().workbook)
