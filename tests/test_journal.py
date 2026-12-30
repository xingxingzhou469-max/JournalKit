"""Offline V1 acceptance tests. Run with python3 -m unittest discover -s tests -v."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO/"skills/journal-kit/scripts")]

from analyze_style import analyze, measure
from collect import collect, compare
from core import doi, dump, issn, load
from install import install
from journal import audit
from report import corpus, evidence, reports, safe_cell
from texcheck import validate


class JournalKit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "论文 项目"
        self.project.mkdir()
        self.kit = self.project / "期刊"
        shutil.copytree(REPO / "examples/jfsr", self.kit)
        self.data = self.kit / "data"
        self.raw = load(self.data / "recent_papers.json")
        self.quiet = redirect_stdout(io.StringIO())
        self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)

    def test_example_and_round_trip(self):
        audit(self.kit, kit=True)
        calculated, outputs, pending = reports(self.kit)
        self.assertEqual((calculated["included"], calculated["excluded"], pending), (100, 9, 4))
        self.assertEqual(calculated["body_words"]["sum"], 109955)
        self.assertEqual(calculated["body_words"]["median"], 9524.5)
        self.assertEqual((calculated["tables"]["sum"], calculated["figures"]["sum"]), (105, 16))
        self.assertEqual(calculated["page_count"]["n"], 83)
        self.assertEqual(sum(calculated["years"].values()), 100)
        self.assertEqual(sum(calculated["themes"].values()), 100)
        for name in outputs:
            (self.kit / name).unlink()
        audit(self.kit, save=True)
        audit(self.kit, kit=True)
        with (self.data/"recent_papers_summary.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual([p["doi"] for p in csv.DictReader(f)],
                             [p["doi"] for p in self.raw["papers"] if p["decision"] == "include"])

    def test_word_count_regression(self):
        f = self.kit / "LANGUAGE_STYLE_GUIDE.md"
        f.write_text(f.read_text(encoding="utf-8").replace("109,955", "107,000"), encoding="utf-8")
        before = f.read_bytes()
        with self.assertRaisesRegex(ValueError, "109955"):
            audit(self.kit, kit=True)
        self.assertEqual(before, f.read_bytes())

    def test_csv_drift(self):
        f = self.data/"recent_papers_summary.csv"
        f.write_text("doi\n10.1000/changed\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "csv"):
            audit(self.kit)

    def test_incomplete_kit(self):
        (self.kit/"templates/cover_letter_template.md").unlink()
        audit(self.kit)
        with self.assertRaisesRegex(ValueError, "cover_letter"):
            audit(self.kit, kit=True)

    def test_normalization_and_identifiers(self):
        self.assertEqual(issn("09208550"), "0920-8550")
        self.assertEqual(doi(" DOI:10.1234/SufFix "), "10.1234/suffix")
        with self.assertRaises(ValueError):
            issn("0920-8551")
        with self.assertRaises(ValueError):
            doi("https://example.org/data")

    def test_duplicated_link(self):
        row = self.raw["papers"][0]
        self.raw["papers"][1]["doi"] = "https://doi.org/" + row["doi"].upper()
        with self.assertRaisesRegex(ValueError, "重复 DOI"):
            corpus(self.raw)

    def test_exclusion_requires_reason(self):
        next(p for p in self.raw["papers"] if p["decision"] == "exclude")["reason"] = ""
        with self.assertRaisesRegex(ValueError, "排除理由"):
            corpus(self.raw)

    def test_no_implicit_screening(self):
        self.raw["papers"][0]["decision"] = "pending"
        with self.assertRaisesRegex(ValueError, "decision"):
            corpus(self.raw)

    def test_no_out_of_period_records(self):
        self.raw["papers"][0]["published_online"] = "2021-12-31"
        with self.assertRaisesRegex(ValueError, "越界"):
            corpus(self.raw)

    def test_unsafe_cell(self):
        self.assertTrue(safe_cell("   =1+2").startswith("'"))
        self.assertEqual(safe_cell("Study of prices"), "Study of prices")

    def test_missing_action(self):
        rules = load(self.data/"evidence.json")
        next(x for x in rules if x["type"] == "pending")["action"] = "  "
        with self.assertRaisesRegex(ValueError, "action"):
            evidence(rules)

    def change_measurement(self, key, value):
        dest = self.data / "measurements.json"
        m = load(dest)
        m["style"][0][key] = value
        dest.write_text(dump(m), encoding="utf-8")

    def test_outside_corpus(self):
        self.change_measurement("doi", "10.1000/outside")
        with self.assertRaisesRegex(ValueError, "纳入集"):
            reports(self.kit)

    def test_bad_word_count(self):
        self.change_measurement("body_words", True)
        with self.assertRaisesRegex(ValueError, "body_words"):
            reports(self.kit)

    def test_no_full_text(self):
        f = self.data/"measurements.json"
        f.write_text(dump(dict(style_method="无可读正文", style=[], visual_method="无图表", visual=[])),
                     encoding="utf-8")
        stats, _, _ = reports(self.kit)
        self.assertEqual(stats["body_words"]["n"], 0)
        self.assertIsNone(stats["tables"]["sum"])
        self.assertIn("摘要", stats["style_scope"])

    def test_style_local(self):
        self.assertEqual(measure("We study bank-level credit. We find little.")["term_counts"]["we"], 2)
        f = self.project/"sample.txt"
        f.write_text("We study bank-level credit. We find little.", encoding="utf-8")
        index = self.project/"index.json"
        index.write_text(dump([dict(doi="10.1234/ABC", file=f.name, version="test",
                                    url="https://example.org")]), encoding="utf-8")
        self.assertEqual(analyze(index)["style"][0]["body_words"], 7)

    def test_dual_install_and_protect(self):
        for name, dirname in (("codex", ".agents"), ("claude", ".claude")):
            install(name, self.project)
            self.assertIn("已安装", install(name, self.project))
            f = self.project/dirname/"skills/journal-kit/SKILL.md"
            f.write_text("local edits", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "未覆盖"):
                install(name, self.project)
            self.assertEqual(f.read_text(encoding="utf-8"), "local edits")

    def test_no_author_page_in_archive(self):
        for name in ("title_page.tex", "../title_page.tex", "author.png", "manuscript.pdf"):
            with self.assertRaisesRegex(ValueError, "拒绝"):
                validate(self.kit/"latex", [name], None, True)

    def test_compare_sources(self):
        a = {"papers": [{"doi": "10.1000/A", "title": "A"}, {"doi": "10.1000/B", "title": "B"}]}
        b = {"results": [{"doi": "https://doi.org/10.1000/a"}, {"doi": "10.1000/C"}, {}]}
        self.assertEqual(compare(a, [b]), dict(matched=1, titles_matched=0, titles_unavailable=["10.1000/a"],
                                              title_conflicts=[], only_candidates=["10.1000/b"],
                                              only_openalex=["10.1000/c"], rows_without_doi=1))

    def test_title_check_and_incomplete_export(self):
        row = {"doi": "10.1000/A", "title": "A-B: deposits"}
        data = {"papers": [row]}
        other = {"results": [{**row, "title": "a b Deposits"}], "meta": {"count": 1}}
        self.assertEqual(compare(data, [other])["titles_matched"], 1)
        other["results"][0]["title"] = "Other work"
        self.assertEqual(compare(data, [other])["title_conflicts"], ["10.1000/a"])
        other["meta"]["count"] = 2
        with self.assertRaisesRegex(ValueError, "分页"):
            compare(data, [other])

    @staticmethod
    def page(n, start=0, total=201):
        return {"status": "ok", "message": {"total-results": total, "next-cursor": "a=b&c",
                "items": [{"DOI": f"10.1234/TEST{i}", "ISSN": ["0920-8550"], "title": ["A &amp; B"],
                           "published-online": {"date-parts": [[2025, 1, 1]]}, "page": "10-21"}
                          for i in range(start, start+n)]}}

    @patch("collect.time.sleep")
    def test_pagination_and_existing_data(self, _):
        target = self.project/"queue.json"
        calls = []

        def fetch(url):
            calls.append(url)
            return self.page(200) if len(calls) == 1 else self.page(1, 200)

        params = [target, "Test", "0920-8550", "2025-01-01", "2025-02-01"]
        with self.assertRaisesRegex(ValueError, "200/201"):
            collect(*params, 1, fetcher=fetch)
        self.assertFalse(target.exists())
        calls.clear()
        collect(*params, 2, fetcher=fetch)
        self.assertIn("a%3Db%26c", calls[1])
        result = load(target)
        self.assertEqual(len(result["papers"]), 201)
        self.assertEqual(result["papers"][0]["title"], "A & B")
        self.assertEqual(result["papers"][0]["page_count"], 12)
        with self.assertRaisesRegex(ValueError, "未覆盖"):
            collect(*params, 2, fetcher=fetch)

    def test_conflicting_duplicate(self):
        response = self.page(2, total=1)
        second = response["message"]["items"][1]
        second["DOI"] = "10.1234/TEST0"
        second["title"] = ["Different title"]
        with self.assertRaisesRegex(ValueError, "冲突"):
            collect(self.project/"bad.json", "Test", "0920-8550", "2025-01-01", "2025-01-31", 2,
                    fetcher=lambda _: response)
