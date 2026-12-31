#!/usr/bin/env python3
"""audit-a-model: Independent BASELINE_STANDARD v1.0 Excel workbook auditor (openpyxl, offline, zero network)."""
import argparse, re, sys
try:
    import openpyxl
except ImportError:
    openpyxl = None

EXCEL_ERRORS = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!"}

def normalize_formula(f):
    if not isinstance(f, str) or not f.startswith("="):
        return None
    return re.sub(r"[A-Z]+\d+", "CELL", f)

def audit(path):
    if openpyxl is None:
        raise SystemExit("openpyxl is required: pip install openpyxl")
    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    critical, warnings = [], []
    formula_cells, input_cells = 0, 0

    # Check ALL_CHECKS_PASS named range or Checks!C4 if Checks tab exists
    if "Checks" in wb_v.sheetnames:
        chk_val = wb_v["Checks"]["C4"].value
        if chk_val is False or str(chk_val).upper() == "FALSE":
            critical.append(f"Checks!C4 (ALL_CHECKS_PASS) evaluated to FALSE")

    for name in wb_f.sheetnames:
        ws_f, ws_v = wb_f[name], wb_v[name]
        top_text = " ".join(str(ws_f.cell(r, c).value or "") for r in range(1, 5) for c in range(1, min(ws_f.max_column + 1, 10)))
        if name not in ("Cover", "Sources", "Checks") and not re.search(r"(units|usd|eur|gbp|million|billion|\$|%|M\b)", top_text, re.I):
            warnings.append(f"[{name}] Missing explicit units/currency header in rows 1-4")

        for r in range(1, ws_f.max_row + 1):
            label = str(ws_f.cell(r, 1).value or "").strip()
            for c in range(1, ws_f.max_column + 1):
                fv, vv = ws_f.cell(r, c).value, ws_v.cell(r, c).value
                coord = f"{name}!{openpyxl.utils.get_column_letter(c)}{r}"
                if isinstance(vv, str) and vv.strip() in EXCEL_ERRORS:
                    critical.append(f"Formula error {vv.strip()} at {coord} (formula: {fv})")
                if isinstance(fv, str) and fv.startswith("="):
                    formula_cells += 1
                    if "TABLE(" in fv.upper():
                        critical.append(f"Forbidden TABLE() data table at {coord} (use explicit formulas)")
                elif isinstance(fv, (int, float)) and c >= 2:
                    input_cells += 1

                if "balance check" in label.lower() and c >= 2 and isinstance(vv, (int, float)):
                    if abs(float(vv)) > 0.1:
                        critical.append(f"Balance sheet out of balance at {coord}: {vv}")

    print(f"Workbook: {path}")
    print(f"Sheets: {', '.join(wb_f.sheetnames)} | Formula cells: {formula_cells} | Numeric inputs: {input_cells} | Named ranges: {len(wb_f.defined_names)}")
    if critical:
        print("CRITICAL ERRORS:")
        for e in critical: print("  -", e)
    if warnings:
        print("WARNINGS:")
        for w in warnings: print("  -", w)
    ok = len(critical) == 0 and formula_cells > 0
    if formula_cells == 0:
        print("CRITICAL: Workbook contains zero dynamic formulas.")
    print(f"Model Audit Verdict: {'PASS' if ok else 'FAIL'} ({len(critical)} critical, {len(warnings)} warnings)")
    return 0 if ok else 1

def main():
    p = argparse.ArgumentParser(description="Audit an Excel financial model against BASELINE_STANDARD v1.0")
    p.add_argument("workbook", help="Path to .xlsx workbook")
    args = p.parse_args()
    sys.exit(audit(args.workbook))

if __name__ == "__main__":
    main()
