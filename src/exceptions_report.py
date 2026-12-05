"""Exceptions report, Project 2.

Turns the held-aside accounts into the document a Shariah board reads, and compares
what the tool found with what the Pre-Build Declaration predicted before any code
existed. Writes data/output/exceptions_report.md and .html.

Run from the project folder:  python3 src/exceptions_report.py
"""
import html
import re
import sys
from decimal import Decimal
from pathlib import Path

import mapper

TYPE_ORDER = ["Asset", "Liability", "Equity", "Income", "Expense"]
HEADING = "## Expected exceptions, declared before building"


def declared_codes(declaration_text):
    """Old account codes from the table the Stage 2 declaration wrote."""
    start = declaration_text.find(HEADING)
    if start < 0:
        raise mapper.MappingError("the declaration has no 'Expected exceptions' section")
    section = declaration_text[start + len(HEADING):]
    nxt = section.find("\n## ")
    if nxt != -1:
        section = section[:nxt]
    return re.findall(r"^\|\s*(\d{4})\s*\|", section, re.M)


def compare(held, declared):
    found = [r["old_code"] for r in held]
    return {
        "both": [c for c in found if c in declared],
        "new": [c for c in found if c not in declared],
        "missing": [c for c in declared if c not in found],
    }


def side(row):
    if row["net"] > 0:
        return f"Dr {row['net']:,.2f}"
    if row["net"] < 0:
        return f"Cr {-row['net']:,.2f}"
    return "nil"


def build(root):
    root = Path(root)
    mapped, held, gates = mapper.run(root)
    old_chart = mapper.load_inputs(root)[0]
    declared = declared_codes((root / "docs/PRE_BUILD_DECLARATION.md").read_text())
    cmp = compare(held, declared)
    by_type = {}
    for r in held:
        by_type.setdefault(old_chart[r["old_code"]]["account_type"], []).append(r)
    net = sum(r["net"] for r in held)
    review = [r for r in held if r["shariah_review"] == "Yes"]
    action = [r for r in held if r["shariah_review"] != "Yes"]
    return {"held": held, "by_type": by_type, "net": net, "review": review, "action": action,
            "cmp": cmp, "declared": declared, "gates": gates, "mapped_count": len(mapped)}


def markdown(d):
    L = ["# Exceptions report: Amwal Commercial Bank (fictional)", "",
         f"{len(d['held'])} of the client's accounts could not be mapped safely and are held aside. "
         f"Their combined balance is **{'Dr' if d['net'] > 0 else 'Cr'} {abs(d['net']):,.2f}** (PKR). "
         "Nothing here has been converted; each line waits for a decision.", "",
         f"- **For the Shariah board:** {len(d['review'])} accounts need a ruling or a contract choice.",
         f"- **For the finance team:** {len(d['action'])} accounts need clearing or analysis, with no Shariah ruling.",
         ""]
    L += ["## Decisions for the Shariah board", "",
          "| Old code | Old account | Balance (PKR) | Why | Likely home |", "|---|---|---|---|---|"]
    for t in TYPE_ORDER:
        for r in d["by_type"].get(t, []):
            if r["shariah_review"] == "Yes":
                home = f"{r['suggested_target']} {r['suggested_target_name']}" if r["suggested_target"] else "none suggested"
                L.append(f"| {r['old_code']} | {r['old_name']} | {side(r)} | {r['reason']} | {home} |")
    L += ["", "## Actions for the finance team", "",
          "| Old code | Old account | Balance (PKR) | What is needed |", "|---|---|---|---|"]
    for r in d["action"]:
        L.append(f"| {r['old_code']} | {r['old_name']} | {side(r)} | {r['reason']} |")
    c = d["cmp"]
    L += ["", "## Predicted before building versus found", "",
          f"Stage 2 declared {len(d['declared'])} accounts as likely exceptions, before any code existed.", "",
          f"- Declared and found: {len(c['both'])}",
          f"- Found but not declared: {len(c['new'])}",
          f"- Declared but not found: {len(c['missing'])}", ""]
    if c["new"]:
        L += ["Found but not declared:", ""]
        names = {r["old_code"]: r for r in d["held"]}
        for code in c["new"]:
            L.append(f"- {code} {names[code]['old_name']}: {names[code]['reason']}")
        L.append("")
    L += ["## Reconciliation", ""]
    for name, ok, detail in d["gates"]:
        L.append(f"- [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    return "\n".join(L) + "\n"


CSS = """body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f5f6f4;color:#1b1f1d}
header{padding:20px 28px;background:#0f3d2e;color:#fff}h1{margin:0 0 6px;font-size:24px}
.tiles{display:flex;gap:14px;flex-wrap:wrap;padding:18px 28px}
.tile{background:#fff;border:1px solid #d6dbd7;border-radius:10px;padding:14px 18px;min-width:180px}
.tile b{display:block;font-size:26px;color:#0f3d2e}
main{padding:0 28px 40px}h2{color:#0f3d2e;margin-top:30px}
table{border-collapse:collapse;width:100%;font-size:16px;background:#fff}
th{background:#0f3d2e;color:#fff;text-align:left;padding:10px}
td{padding:10px;border-bottom:1px solid #d6dbd7;vertical-align:top}
.n{white-space:nowrap;font-family:Consolas,monospace}.c{font-family:Consolas,monospace;font-weight:700}
.sub{color:#555;font-size:14px}.pass{color:#1f7a3d;font-weight:700}.fail{color:#a4261b;font-weight:700}"""


def html_page(d):
    e = html.escape
    c = d["cmp"]

    def rows(items, with_home):
        out = []
        for r in items:
            home = ""
            if with_home:
                home = (f"<td>{e(r['suggested_target'])} {e(r['suggested_target_name'])}</td>"
                        if r["suggested_target"] else "<td class='sub'>none suggested</td>")
            out.append(f"<tr><td class='c'>{e(r['old_code'])}</td><td>{e(r['old_name'])}</td>"
                       f"<td class='n'>{e(side(r))}</td><td>{e(r['reason'])}</td>{home}</tr>")
        return "".join(out)

    ordered_review = [r for t in TYPE_ORDER for r in d["by_type"].get(t, []) if r["shariah_review"] == "Yes"]
    new_rows = "".join(f"<li><b>{e(r['old_code'])}</b> {e(r['old_name'])}: {e(r['reason'])}</li>"
                       for r in d["held"] if r["old_code"] in c["new"]) or "<li>none</li>"
    gates = "".join(f"<li><span class='{'pass' if ok else 'fail'}'>{'PASS' if ok else 'FAIL'}</span> "
                    f"{e(n)}: {e(x)}</li>" for n, ok, x in d["gates"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Exceptions report</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>
<header><h1>Exceptions report: Amwal Commercial Bank (fictional)</h1>
<div>Accounts held aside until a decision is made. Nothing here has been converted.</div></header>
<div class="tiles">
<div class="tile"><b>{len(d['held'])}</b>accounts held aside</div>
<div class="tile"><b>{len(d['review'])}</b>for the Shariah board</div>
<div class="tile"><b>{len(d['action'])}</b>for the finance team</div>
<div class="tile"><b>{'Dr' if d['net'] > 0 else 'Cr'} {abs(d['net']) / Decimal(10**9):,.2f} bn</b>net balance held aside (PKR)</div>
</div><main>
<h2>Decisions for the Shariah board</h2>
<table><tr><th>Old code</th><th>Old account</th><th>Balance (PKR)</th><th>Why</th><th>Likely home</th></tr>{rows(ordered_review, True)}</table>
<h2>Actions for the finance team</h2>
<table><tr><th>Old code</th><th>Old account</th><th>Balance (PKR)</th><th>What is needed</th></tr>{rows(d['action'], False)}</table>
<h2>Predicted before building versus found</h2>
<p>Stage 2 declared {len(d['declared'])} likely exceptions before any code existed.
Declared and found: <b>{len(c['both'])}</b>. Found but not declared: <b>{len(c['new'])}</b>.
Declared but not found: <b>{len(c['missing'])}</b>.</p><ul>{new_rows}</ul>
<h2>Reconciliation</h2><ul>{gates}</ul></main></body></html>"""


def main():
    root = Path(__file__).resolve().parent.parent
    try:
        d = build(root)
    except mapper.MappingError as ex:
        print(f"REFUSED: {ex}")
        return 1
    out = root / "data/output"
    (out / "exceptions_report.md").write_text(markdown(d))
    (out / "exceptions_report.html").write_text(html_page(d), encoding="utf-8")
    c = d["cmp"]
    print(f"{len(d['held'])} accounts held aside: {len(d['review'])} for the Shariah board, "
          f"{len(d['action'])} for the finance team")
    print(f"Declared in Stage 2: {len(d['declared'])}; declared and found {len(c['both'])}, "
          f"found but not declared {len(c['new'])} ({' '.join(c['new'])}), "
          f"declared but not found {len(c['missing'])}")
    print("Wrote data/output/exceptions_report.md and exceptions_report.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
