"""Stage 6: attacks on the engine. Each test feeds it something wrong and checks that it
refuses clearly, writes nothing, and never prints a Python traceback.
Run: python3 -m unittest discover -s tests -v
"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))
import mapper  # noqa: E402
from test_mapper import make_project, write  # noqa: E402

OUTPUTS = ("mapped_trial_balance.csv", "held_aside.csv", "reconciliation.txt",
           "exceptions_report.md", "exceptions_report.html")


class Attacks(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()

    def outputs(self):
        out = self.tmp / "data/output"
        return [n for n in OUTPUTS if (out / n).exists()]

    def refused(self, pattern):
        with self.assertRaisesRegex(mapper.MappingError, pattern):
            mapper.run(self.tmp)
        self.assertEqual(self.outputs(), [], "a refused run must leave no output files")

    def test_text_in_an_amount_column_is_refused(self):
        make_project(self.tmp, tb=[["1001", "Cash", "N/A", "0"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "500"]])
        self.refused("not an amount")

    def test_nan_and_infinity_are_not_amounts(self):
        make_project(self.tmp, tb=[["1001", "Cash", "NaN", "0"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "500"]])
        self.refused("not an amount")

    def test_a_missing_column_is_named(self):
        make_project(self.tmp)
        write(self.tmp / "data/input/trial_balance.csv", ["account_code", "account_name", "debit"],
              [["1001", "Cash", "100"]])
        self.refused("missing column.*credit")

    def test_an_unbalanced_trial_balance_is_refused(self):
        make_project(self.tmp, tb=[["1001", "Cash", "100", "0"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "499"]])
        self.refused("does not balance")

    def test_an_empty_trial_balance_is_refused(self):
        make_project(self.tmp, tb=[])
        self.refused("no accounts")

    def test_a_repeated_account_in_the_clients_chart_is_refused(self):
        make_project(self.tmp)
        write(self.tmp / "data/input/conventional_chart.csv", ["account_code", "account_name", "account_type", "normal_balance"],
              [["1001", "Cash", "Asset", "Debit"], ["1001", "Cash again", "Asset", "Debit"],
               ["1200", "Loans", "Asset", "Debit"], ["3001", "Capital", "Equity", "Credit"]])
        self.refused("twice")

    def test_a_repeated_account_number_in_the_aaoifi_chart_is_refused(self):
        make_project(self.tmp)
        write(self.tmp / "data/input/aaoifi_chart_p01.csv", ["Account Name", "Account Number", "Is Group"],
              [["Cash in Hand", "11100", "0"], ["Cash again", "11100", "0"], ["Paid-up Capital", "41100", "0"]])
        self.refused("twice")

    def test_a_trial_balance_from_another_chart_is_refused(self):
        make_project(self.tmp, tb=[["1001", "Petty cash", "100", "0"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "500"]])
        self.refused("name")

    def test_a_refused_run_removes_the_files_of_the_last_good_run(self):
        make_project(self.tmp)
        mapper.run(self.tmp)
        (self.tmp / "data/output/exceptions_report.md").write_text("old report")
        self.assertEqual(len(self.outputs()), 4)
        rules = self.tmp / "rules/mapping_rules.csv"
        with open(rules, newline="") as f:
            rows = list(csv.reader(f))
        write(rules, rows[0], [r for r in rows[1:] if r[0] != "1001"])
        self.refused("no rule for old account 1001")

    def test_debit_and_credit_on_one_line_net_off(self):
        make_project(self.tmp, tb=[["1001", "Cash", "150", "50"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "500"]])
        mapped, held, gates = mapper.run(self.tmp)
        self.assertEqual(str(mapped[0]["debit"]), "100.00")
        self.assertTrue(all(ok for _n, ok, _d in gates))

    def test_a_file_saved_by_excel_with_a_byte_order_mark_is_read(self):
        make_project(self.tmp)
        p = self.tmp / "data/input/trial_balance.csv"
        p.write_bytes(b"\xef\xbb\xbf" + p.read_bytes())
        mapped, held, gates = mapper.run(self.tmp)
        self.assertTrue(all(ok for _n, ok, _d in gates))

    def test_codes_with_stray_spaces_still_match(self):
        make_project(self.tmp, tb=[[" 1001 ", "Cash", "100", "0"], ["1200", "Loans", "400", "0"], ["3001", "Capital", "0", "500"]])
        mapped, held, gates = mapper.run(self.tmp)
        self.assertEqual([r["new_account"] for r in mapped], ["11100", "41100"])


if __name__ == "__main__":
    unittest.main()
