import csv
from pathlib import Path
import tempfile
import unittest

from progress import DEP, GAME, UNKNOWN, Symbol, classify, coverage, exact_symbols, outer_owner


def row(name, start, size, section=1, isa="Thumb"):
    return Symbol(name, start, size, section, isa)


class AttributionTests(unittest.TestCase):
    def test_game_owner_not_argument_namespace(self):
        name = "_ZN9PlayLayer7exampleEPN7cocos2d6CCNodeE"
        self.assertEqual(outer_owner(name), "PlayLayer")
        self.assertEqual(classify(name)[0], GAME)

    def test_library_owner_and_qualified_thunks(self):
        self.assertEqual(classify("_ZThn12_NK7cocos2d6CCNode7exampleEv")[0], DEP)
        self.assertEqual(classify("_ZTv0_n12_N9PlayLayer7exampleEv")[0], GAME)
        self.assertEqual(classify("_ZSt7examplev")[0], DEP)
        self.assertEqual(classify("jpeg_read_header")[0], DEP)

    def test_unreviewed_owner_not_dependency_parameter(self):
        self.assertEqual(classify("_ZN7Generic7exampleEPN7cocos2d6CCNodeE")[0], UNKNOWN)
        self.assertEqual(classify("unidentified_plain_name")[0], UNKNOWN)


class CoverageTests(unittest.TestCase):
    def test_exact_shorter_alias_does_not_count_whole_entry(self):
        rows = [row("_ZN9PlayLayer1aEv", 10, 10), row("short_alias", 10, 4)]
        totals, conflicts, overlap = coverage(rows, {"short_alias"})
        self.assertEqual(totals[GAME], {
            "functions_total": 1, "functions_exact": 0,
            "executable_bytes_total": 10, "executable_bytes_exact": 4,
        })
        self.assertEqual((conflicts, overlap), (0, 0))

    def test_same_domain_overlapping_functions_union_exact_bytes(self):
        a, b = "_ZN9PlayLayer1aEv", "_ZN9PlayLayer1bEv"
        rows = [row(a, 10, 10), row(b, 15, 10)]
        totals, _, _ = coverage(rows, {a, b})
        self.assertEqual(totals[GAME], {
            "functions_total": 2, "functions_exact": 2,
            "executable_bytes_total": 15, "executable_bytes_exact": 15,
        })

    def test_ownership_conflicts_and_range_overlap_are_conservative(self):
        a, b = "_ZN9PlayLayer1aEv", "png_read_info"
        rows = [row(a, 10, 10), row(b, 15, 15), row("jpeg_read_header", 10, 10)]
        totals, conflicts, overlap = coverage(rows, {a})
        self.assertEqual(conflicts, 1)
        self.assertEqual(overlap, 5)
        self.assertEqual(totals[UNKNOWN]["functions_exact"], 1)
        self.assertEqual(totals[UNKNOWN]["executable_bytes_exact"], 10)
        self.assertEqual(totals[DEP]["executable_bytes_total"], 10)
        self.assertEqual(sum(x["executable_bytes_total"] for x in totals.values()), 20)

    def test_sections_retained_and_multiple_isa_alias_unknown(self):
        a, b, c = "_ZN9PlayLayer1aEv", "_ZN9PlayLayer1bEv", "other_alias"
        rows = [row(a, 10, 10), row(b, 10, 10, section=2), row(c, 10, 10, isa="ARM")]
        totals, conflicts, overlap = coverage(rows, {a, b})
        self.assertEqual(totals[UNKNOWN]["executable_bytes_exact"], 10)
        self.assertEqual(totals[GAME]["executable_bytes_exact"], 10)
        self.assertEqual((conflicts, overlap), (1, 0))


class MatchReportTests(unittest.TestCase):
    name = "_ZN9PlayLayer1aEv"

    def write(self, path, values):
        with path.open("w", encoding="utf-8", newline="") as handle:
            w = csv.writer(handle, delimiter="\t")
            w.writerow("status apk_address apk_bytes built_bytes symbol method first_difference".split())
            w.writerows(values)

    def test_accept_only_complete_exact_symbol(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matches.tsv"
            expected = [row(self.name, 0x10, 10)]
            values = ["exact", "0x10", "10", "10", self.name, "method()", ""]
            self.write(path, [values])
            self.assertEqual(exact_symbols(path, expected), ({self.name}, {"exact": 1}))
            values[3] = "8"
            self.write(path, [values])
            with self.assertRaisesRegex(ValueError, "Inconsistent exact"):
                exact_symbols(path, expected)

    def test_no_double_count_by_duplicate_matcher_row(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matches.tsv"
            values = ["translated", "0x10", "10", "8", self.name, "method()", "0"]
            self.write(path, [values, values])
            with self.assertRaisesRegex(ValueError, "Duplicate matcher row"):
                exact_symbols(path, [row(self.name, 0x10, 10)])


if __name__ == "__main__":
    unittest.main()
