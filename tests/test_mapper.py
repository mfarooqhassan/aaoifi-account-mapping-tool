"""Tests for the mapping engine. Run from the project folder:
python3 -m unittest discover -s tests -v
"""
import csv
import re
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import mapper  # noqa: E402


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def make_project(tmp, rules=None, tb=None):
    """A tiny client: cash, a loan (exception), capital."""
    write(tmp / "data/input/conventional_chart.csv", ["account_code", "account_name", "account_type", "normal_balance"],
          [["1001", "Cash", "Asset", "Debit"], ["1200", "Loans", "Asset", "Debit"], ["3001", "Capital", "Equity", "Credit"]])
    write(tmp / "data/input/trial_balance.csv", ["account_code", "account_name", "debit", "credit"],
          tb if tb is not None else
          [["1001", "Cash", "100.00", "0"], ["1200", "Loans", "400.00", "0"], ["3001", "Capital", "0", "500.00"]])
    write(tmp / "data/input/aaoifi_chart_p01.csv", ["Account Name", "Account Number", "Is Group"],
          [["Cash in Hand", "11100", "0"], ["Assets", "10000", "1"], ["Paid-up Capital", "41100", "0"]])
    write(tmp / "rules/mapping_rules.csv",
          ["old_code", "old_name", "action", "new_account", "new_account_name", "suggested_target",
           "suggested_target_name", "reason", "shariah_review"],
          rules if rules is not None else
          [["1001", "Cash", "map", "11100", "Cash in Hand", "", "", "same", "No"],
                    ["1200", "Loans", "exception", "", "", "", "", "interest", "Yes"],
                    ["3001", "Capital", "map", "41100", "Paid-up Capital", "", "", "same", "No"]])
    return tmp


class SmallClient(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()

    def test_exception_is_held_aside_and_gates_pass(self):
        make_project(self.tmp)
        mapped, held, gates = mapper.run(self.tmp)
        self.assertEqual([r["new_account"] for r in mapped], ["11100", "41100"])
        self.assertEqual([r["old_code"] for r in held], ["1200"])
        self.assertTrue(all(ok for _n, ok, _d in gates), gates)
        # mapped alone does not balance; it is off by exactly the held-aside net
        self.assertEqual(sum(r["net"] for r in mapped), Decimal("-400.00"))

    def test_two_old_accounts_into_one_new_account_are_netted(self):
        rules = [["1001", "Cash", "map", "11100", "", "", "", "x", "No"],
                 ["1200", "Loans", "map", "11100", "", "", "", "x", "No"],
                 ["3001", "Capital", "map", "41100", "", "", "", "x", "No"]]
        make_project(self.tmp, rules=rules)
        mapped, held, _g = mapper.run(self.tmp)
        self.assertEqual(held, [])
        self.assertEqual(mapped[0]["debit"], Decimal("500.00"))
        self.assertEqual(mapped[0]["sources"], "1001 1200")

    def test_account_without_rule_is_refused(self):
        rules = [["1001", "Cash", "map", "11100", "", "", "", "x", "No"],
                 ["3001", "Capital", "map", "41100", "", "", "", "x", "No"]]
        make_project(self.tmp, rules=rules)
        with self.assertRaisesRegex(mapper.MappingError, "no rule for old account 1200"):
            mapper.run(self.tmp)

    def test_rule_to_group_heading_is_refused(self):
        rules = [["1001", "Cash", "map", "10000", "", "", "", "x", "No"],
                 ["1200", "Loans", "exception", "", "", "", "", "x", "Yes"],
                 ["3001", "Capital", "map", "41100", "", "", "", "x", "No"]]
        make_project(self.tmp, rules=rules)
        with self.assertRaisesRegex(mapper.MappingError, "group heading"):
            mapper.run(self.tmp)

    def test_rule_to_unknown_new_account_is_refused(self):
        rules = [["1001", "Cash", "map", "99999", "", "", "", "x", "No"],
                 ["1200", "Loans", "exception", "", "", "", "", "x", "Yes"],
                 ["3001", "Capital", "map", "41100", "", "", "", "x", "No"]]
        make_project(self.tmp, rules=rules)
        with self.assertRaisesRegex(mapper.MappingError, "not in the AAOIFI chart"):
            mapper.run(self.tmp)

    def test_stale_rule_name_is_refused(self):
        rules = [["1001", "Petty cash", "map", "11100", "", "", "", "x", "No"],
                 ["1200", "Loans", "exception", "", "", "", "", "x", "Yes"],
                 ["3001", "Capital", "map", "41100", "", "", "", "x", "No"]]
        make_project(self.tmp, rules=rules)
        with self.assertRaisesRegex(mapper.MappingError, "stale"):
            mapper.run(self.tmp)

    def test_same_account_twice_in_trial_balance_is_refused(self):
        tb = [["1001", "Cash", "100", "0"], ["1001", "Cash", "50", "0"], ["3001", "Capital", "0", "150"]]
        make_project(self.tmp, tb=tb)
        with self.assertRaisesRegex(mapper.MappingError, "twice"):
            mapper.run(self.tmp)

    def test_amounts_are_exact_decimals(self):
        self.assertEqual(mapper.money("1,234.565"), Decimal("1234.57"))
        self.assertEqual(mapper.money(""), Decimal("0.00"))

    def test_running_twice_gives_identical_files(self):
        make_project(self.tmp)
        mapper.run(self.tmp)
        first = {p.name: p.read_bytes() for p in (self.tmp / "data/output").iterdir()}
        mapper.run(self.tmp)
        second = {p.name: p.read_bytes() for p in (self.tmp / "data/output").iterdir()}
        self.assertEqual(first, second)


class Source(unittest.TestCase):
    def test_no_account_number_is_written_in_the_engine(self):
        text = (ROOT / "src/mapper.py").read_text()
        self.assertEqual(re.findall(r"\b[1-7]\d{4}\b", text), [])


@unittest.skipUnless((ROOT / "rules/mapping_rules.csv").exists() and
                     (ROOT / "data/input/aaoifi_chart_p01.csv").exists(), "project data not present")
class RealClient(unittest.TestCase):
    """The Amwal Commercial Bank files, copied so the project data is never touched."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        shutil.copytree(ROOT / "data/input", self.tmp / "data/input")
        shutil.copytree(ROOT / "rules", self.tmp / "rules")

    def tearDown(self):
        self._t.cleanup()

    def test_all_gates_pass_on_the_real_client(self):
        mapped, held, gates = mapper.run(self.tmp)
        for name, ok, detail in gates:
            self.assertTrue(ok, f"{name}: {detail}")
        self.assertEqual(len(held), 30)
        self.assertEqual(sum(len(r["sources"].split()) for r in mapped), 42)

    def test_every_new_account_used_exists_in_the_chart(self):
        mapped, _h, _g = mapper.run(self.tmp)
        chart = {r["Account Number"] for r in mapper.read_csv(self.tmp / "data/input/aaoifi_chart_p01.csv")}
        self.assertTrue({r["new_account"] for r in mapped} <= chart)

    def test_nothing_is_lost_in_rupees(self):
        mapped, held, _g = mapper.run(self.tmp)
        tb = mapper.read_csv(self.tmp / "data/input/trial_balance.csv")
        total_in = sum(abs(mapper.money(r["debit"]) - mapper.money(r["credit"])) for r in tb)
        held_abs = sum(abs(r["net"]) for r in held)
        self.assertGreater(total_in, held_abs)
        self.assertEqual(sum(r["net"] for r in mapped) + sum(r["net"] for r in held), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
