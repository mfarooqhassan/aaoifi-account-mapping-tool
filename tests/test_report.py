"""Tests for the exceptions report. Run: python3 -m unittest discover -s tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))
import exceptions_report as er  # noqa: E402
import mapper  # noqa: E402
from test_mapper import make_project  # noqa: E402

DECL = """# Declaration

## Expected exceptions, declared before building

| Old code | Old account | Why we expect a decision |
|---|---|---|
| 1200 | Loans | interest |
| 9999 | Gone | declared but not in the client's rules |

## Amendment 1 (Stage 3)

| 4444 | Not part of the table | ignored |
"""


class Report(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        make_project(self.tmp)
        (self.tmp / "docs").mkdir()
        (self.tmp / "docs/PRE_BUILD_DECLARATION.md").write_text(DECL)

    def tearDown(self):
        self._t.cleanup()

    def test_declared_codes_read_only_the_declared_table(self):
        self.assertEqual(er.declared_codes(DECL), ["1200", "9999"])

    def test_missing_section_is_refused(self):
        with self.assertRaises(mapper.MappingError):
            er.declared_codes("# nothing here")

    def test_comparison_finds_both_new_and_missing(self):
        d = er.build(self.tmp)
        self.assertEqual(d["cmp"]["both"], ["1200"])
        self.assertEqual(d["cmp"]["new"], [])
        self.assertEqual(d["cmp"]["missing"], ["9999"])

    def test_report_shows_the_held_balance_and_the_decision(self):
        d = er.build(self.tmp)
        md = er.markdown(d)
        self.assertIn("Dr 400.00", md)
        self.assertIn("Decisions for the Shariah board", md)
        self.assertIn("| 1200 | Loans |", md)
        self.assertIn("Declared but not found: 1", md)

    def test_html_is_written_and_escaped(self):
        d = er.build(self.tmp)
        page = er.html_page(d)
        self.assertIn("<table>", page)
        self.assertNotIn("<script", page)


if __name__ == "__main__":
    unittest.main()
