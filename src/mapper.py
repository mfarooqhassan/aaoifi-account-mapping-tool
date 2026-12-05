"""Account mapping engine, Project 2.

File in, file out. It reads four files, applies the rule file, and writes a mapped
trial balance and a held-aside list. No account number appears in this file: every
mapping lives in rules/mapping_rules.csv, so a client can read and change it.

Run from the project folder:  python3 src/mapper.py
"""
import csv
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


class MappingError(Exception):
    """Raised when the inputs or the rule file cannot be trusted."""


def money(value):
    """The one place where amounts become Decimal (2 places, ROUND_HALF_UP)."""
    text = str(value).strip().replace(",", "") or "0"
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise MappingError(f"'{value}' is not an amount") from None
    if not amount.is_finite():
        raise MappingError(f"'{value}' is not an amount")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


OUTPUTS = ("mapped_trial_balance.csv", "held_aside.csv", "reconciliation.txt",
           "exceptions_report.md", "exceptions_report.html")
RULE_COLUMNS = ["old_code", "old_name", "action", "new_account", "suggested_target",
                "suggested_target_name", "reason", "shariah_review"]


def read_csv(path, required=()):
    """Read a CSV; refuse clearly when a required column is missing."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            raise MappingError(f"{Path(path).name} is missing column(s): {', '.join(missing)}")
        return list(reader)


def index_by(rows, key, label):
    """Dictionary by account code; refuse when the same code appears twice."""
    found = {}
    for r in rows:
        code = (r[key] or "").strip()
        if code in found:
            raise MappingError(f"{label} lists account {code} twice")
        found[code] = r
    return found


def clear_outputs(root):
    """A refused run must not leave the files of an earlier run behind."""
    for name in OUTPUTS:
        (Path(root) / "data/output" / name).unlink(missing_ok=True)


def load_inputs(root):
    root = Path(root)
    old_chart = index_by(read_csv(root / "data/input/conventional_chart.csv",
                                  ["account_code", "account_name", "account_type"]),
                         "account_code", "the client's chart")
    trial_balance = read_csv(root / "data/input/trial_balance.csv",
                             ["account_code", "account_name", "debit", "credit"])
    new_chart = index_by(read_csv(root / "data/input/aaoifi_chart_p01.csv",
                                  ["Account Number", "Account Name", "Is Group"]),
                         "Account Number", "the AAOIFI chart")
    rules = index_by(read_csv(root / "rules/mapping_rules.csv", RULE_COLUMNS),
                     "old_code", "the rule file")
    return old_chart, trial_balance, new_chart, rules


def validate(old_chart, trial_balance, new_chart, rules):
    """Refuse to run on anything that could give a wrong answer."""
    if not trial_balance:
        raise MappingError("the trial balance has no accounts")
    debits = sum(money(r["debit"]) for r in trial_balance)
    credits = sum(money(r["credit"]) for r in trial_balance)
    if debits != credits:
        raise MappingError(f"the trial balance does not balance: debits {debits:,} credits {credits:,}")
    seen = set()
    for row in trial_balance:
        code = row["account_code"].strip()
        if code in seen:
            raise MappingError(f"trial balance lists account {code} twice")
        seen.add(code)
        if code not in old_chart:
            raise MappingError(f"trial balance account {code} is not in the client's chart")
        if row["account_name"].strip().lower() != old_chart[code]["account_name"].strip().lower():
            raise MappingError(f"account {code} has the name '{row['account_name']}' in the trial balance "
                               f"but '{old_chart[code]['account_name']}' in the client's chart; "
                               "the files may come from different charts")
        if code not in rules:
            raise MappingError(f"no rule for old account {code} {old_chart[code]['account_name']}")
    for code, rule in rules.items():
        if code not in old_chart:
            raise MappingError(f"rule for {code}, but the client has no such account")
        if rule["old_name"].strip().lower() != old_chart[code]["account_name"].strip().lower():
            raise MappingError(f"rule {code} is stale: rule says '{rule['old_name']}', "
                               f"chart says '{old_chart[code]['account_name']}'")
        if rule["action"] not in ("map", "exception"):
            raise MappingError(f"rule {code} has unknown action '{rule['action']}'")
        if rule["action"] == "map":
            target = rule["new_account"].strip()
            if target not in new_chart:
                raise MappingError(f"rule {code} maps to {target}, which is not in the AAOIFI chart")
            if new_chart[target]["Is Group"].strip() not in ("0", ""):
                raise MappingError(f"rule {code} maps to {target}, a group heading that cannot be posted to")


def map_trial_balance(old_chart, trial_balance, new_chart, rules):
    """Return (mapped rows, held-aside rows). Amounts stay Decimal."""
    mapped, held = {}, []
    for row in trial_balance:
        code = row["account_code"].strip()
        debit, credit = money(row["debit"]), money(row["credit"])
        if debit < 0 or credit < 0:
            raise MappingError(f"account {code} has a negative amount")
        net = debit - credit
        rule = rules[code]
        if rule["action"] == "map":
            slot = mapped.setdefault(rule["new_account"].strip(), {"net": ZERO, "sources": []})
            slot["net"] += net
            slot["sources"].append(code)
        else:
            held.append({
                "old_code": code, "old_name": old_chart[code]["account_name"],
                "debit": debit, "credit": credit, "net": net,
                "reason": rule["reason"], "suggested_target": rule["suggested_target"],
                "suggested_target_name": rule["suggested_target_name"],
                "shariah_review": rule["shariah_review"],
            })
    mapped_rows = []
    for acct in sorted(mapped):
        net = mapped[acct]["net"]
        mapped_rows.append({
            "new_account": acct, "new_account_name": new_chart[acct]["Account Name"],
            "debit": net if net > 0 else ZERO, "credit": -net if net < 0 else ZERO,
            "net": net, "sources": " ".join(mapped[acct]["sources"]),
        })
    return mapped_rows, held


def check_gates(trial_balance, mapped_rows, held):
    """The gate checks of the Pre-Build Declaration. Returns a list of (name, passed, detail)."""
    d_in = sum(money(r["debit"]) for r in trial_balance)
    c_in = sum(money(r["credit"]) for r in trial_balance)
    mapped_net = sum(r["net"] for r in mapped_rows)
    held_net = sum(r["net"] for r in held)
    n_mapped_src = sum(len(r["sources"].split()) for r in mapped_rows)
    return [
        ("Old trial balance balances", d_in == c_in, f"debits {d_in:,} credits {c_in:,}"),
        ("Every old account mapped or held aside, none dropped",
         n_mapped_src + len(held) == len(trial_balance),
         f"{n_mapped_src} mapped + {len(held)} held = {len(trial_balance)} accounts"),
        ("Mapped difference equals minus the held-aside net", mapped_net == -held_net,
         f"mapped net {mapped_net:,} held net {held_net:,}"),
        ("Mapped plus held aside balance together", mapped_net + held_net == ZERO,
         f"sum {mapped_net + held_net:,}"),
    ]


def write_outputs(root, mapped_rows, held, gates):
    out = Path(root) / "data/output"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "mapped_trial_balance.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["new_account", "new_account_name", "debit", "credit", "source_old_accounts"])
        for r in mapped_rows:
            w.writerow([r["new_account"], r["new_account_name"], r["debit"], r["credit"], r["sources"]])
    with open(out / "held_aside.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["old_code", "old_name", "debit", "credit", "reason", "suggested_target",
                    "suggested_target_name", "shariah_review"])
        for r in held:
            w.writerow([r["old_code"], r["old_name"], r["debit"], r["credit"], r["reason"],
                        r["suggested_target"], r["suggested_target_name"], r["shariah_review"]])
    lines = ["RECONCILIATION", ""]
    for name, ok, detail in gates:
        lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    (out / "reconciliation.txt").write_text("\n".join(lines) + "\n")


def run(root):
    clear_outputs(root)
    inputs = load_inputs(root)
    validate(*inputs)
    old_chart, trial_balance, new_chart, rules = inputs
    mapped_rows, held = map_trial_balance(old_chart, trial_balance, new_chart, rules)
    gates = check_gates(trial_balance, mapped_rows, held)
    failed = [f"{name} ({detail})" for name, ok, detail in gates if not ok]
    if failed:
        raise MappingError("the reconciliation failed: " + "; ".join(failed))
    write_outputs(root, mapped_rows, held, gates)
    return mapped_rows, held, gates


def main():
    root = Path(__file__).resolve().parent.parent
    try:
        mapped_rows, held, gates = run(root)
    except MappingError as e:
        print(f"REFUSED: {e}")
        return 1
    for name, ok, detail in gates:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"{len(mapped_rows)} new accounts in data/output/mapped_trial_balance.csv; "
          f"{len(held)} accounts in data/output/held_aside.csv")
    return 0 if all(ok for _n, ok, _d in gates) else 1


if __name__ == "__main__":
    sys.exit(main())
