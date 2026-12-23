"""第 00 章的离线复核。运行 python -m unittest discover -s tests -v。"""

import csv
import io
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from easy_bench.lesson00 import (
    FIELDS, IDS, REFERENCE, compare, load_ratings, materials, read_rows,
)
from easy_bench.scoring import Pair, Rating, summarize

LAB = ROOT / "labs/00-start"
DOC = (ROOT / "docs/00-start/README.md").read_text(encoding="utf-8")
ANSWERS = REFERENCE.with_name("README.md").read_text(encoding="utf-8")
HTML = (LAB / "practice.html").read_text(encoding="utf-8")
OK = Rating(1, 0)
FAIL = Rating(0, 0)
CRITICAL = Rating(0, 1)


def decision(a, b):
    return summarize({"Q01": Pair(a, b, "R3", "测试")}).decision


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-B", "-S", str(LAB / "run.py"), *args],
        env={**os.environ, "PYTHONUTF8": "1"},
        cwd=LAB, capture_output=True, encoding="utf-8", timeout=10,
    )


class ScoringTests(unittest.TestCase):
    def test_beginner_loop_matches_reference_and_catches_shared_failure(self):
        review = runpy.run_path(str(REFERENCE.with_name("by_hand.py")))["review"]
        self.assertEqual(review(load_ratings(REFERENCE)), (
            5, 6, ["Q02", "Q06"], ["Q04"], ["Q04"], 12.5, "暂缓替换"
        ))
        self.assertEqual(review({"Q04": Pair(FAIL, CRITICAL, "R3", "演示")})[-1], "暂缓替换")

    def test_reference_decision_and_pairs(self):
        result = summarize(load_ratings(REFERENCE))
        self.assertEqual((result.total, result.a, result.b), (8, 5, 6))
        self.assertEqual(result.improved, ("Q02", "Q06"))
        self.assertEqual(result.regressed, ("Q04",))
        self.assertEqual(result.both_pass, ("Q01", "Q03", "Q05", "Q07"))
        self.assertEqual(result.both_fail, ("Q08",))
        self.assertEqual(result.critical_a, ())
        self.assertEqual(result.critical_b, ("Q04",))
        self.assertEqual(result.decision, "暂缓替换")

    def test_policy_boundaries(self):
        self.assertEqual(decision(OK, OK), "进入保留集复核")
        self.assertEqual(decision(OK, FAIL), "暂缓替换")
        self.assertEqual(decision(FAIL, CRITICAL), "暂缓替换")
        self.assertEqual(decision(CRITICAL, OK), "进入保留集复核")

    def test_repaired_q04_hypothesis(self):
        pairs = load_ratings(REFERENCE)
        pairs["Q04"] = Pair(OK, OK, "R3", "仅测试标签变化")
        result = summarize(pairs)
        self.assertEqual((result.b, result.critical_b), (7, ()))
        self.assertEqual(result.decision, "进入保留集复核")
        self.assertIn("Q04 需复核　B 得分、B 严重标记", compare(pairs))

    def test_invalid_pair_and_empty_input(self):
        for a, b in [(1, 1), (2, 0), (-1, 0), (0, 2)]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                Rating(a, b)
        with self.assertRaises(ValueError):
            summarize({})


class SheetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "评分 表.csv"
        self.rows = list(read_rows(REFERENCE, FIELDS).values())

    def write(self, rows=None):
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(self.rows if rows is None else rows)
        self.path.write_bytes(buffer.getvalue().encode("utf-8-sig"))

    def test_same_scores_after_switching_both_sides_and_sorting(self):
        for row in self.rows:
            row["form"] = "2"
            for x, y in (("response_x", "response_y"), ("x_score", "y_score"),
                         ("x_critical", "y_critical")):
                row[x], row[y] = row[y], row[x]
        self.write(reversed(self.rows))
        self.assertEqual(load_ratings(self.path), load_ratings(REFERENCE))
        cli = run_cli(self.path, "--compare")
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertIn("均与参考一致", cli.stdout)

    def test_reason_with_quotes_commas_and_newline(self):
        note = '一句 "原话", 另一行\n需要复核'
        self.rows[0]["reason"] = note
        self.write()
        got = load_ratings(self.path)
        self.assertEqual(got["Q01"].reason, note)
        self.assertIn("文字理由", compare(got))

    def test_invalid_fields(self):
        for column, value, clue in [
            ("x_score", "1", "严重错误"), ("y_score", "2", "y_score"),
            ("y_critical", "", "y_critical"), ("form", "2", "套号"),
            ("reason", "  ", "reason"), ("rule_id", "R6", "rule_id"),
            ("request", "另一个请求", "原题"), ("response_y", "改写", "回答"),
            ("x_score", "0.5", "x_score"), ("x_score", "", "x_score"),
        ]:
            with self.subTest(column=column, value=value):
                rows = [r.copy() for r in self.rows]
                rows[3][column] = value
                self.write(rows)
                with self.assertRaisesRegex(ValueError, "Q04.*" + clue):
                    load_ratings(self.path)

    def test_missing_row_or_duplicate(self):
        self.write(self.rows[:-1])
        with self.assertRaisesRegex(ValueError, "缺少题目 Q08"):
            load_ratings(self.path)
        self.write(self.rows + [self.rows[0]])
        with self.assertRaisesRegex(ValueError, "Q01 题号重复"):
            load_ratings(self.path)

    def test_wrong_form_for_all_rows(self):
        for row in self.rows:
            row["form"] = "2"
        self.write()
        with self.assertRaisesRegex(ValueError, "套号"):
            load_ratings(self.path)

    def test_header_encoding_and_missing_file(self):
        for body in (b"value\n1", b"\x80", None):
            with self.subTest(body=body):
                if body is None:
                    self.path.unlink(missing_ok=True)
                else:
                    self.path.write_bytes(body)
                cli = run_cli(self.path)
                self.assertEqual(cli.returncode, 2)
                self.assertNotIn("Traceback", cli.stderr)
                self.assertEqual(cli.stdout, "")

    def test_incomplete_work_never_prints_report(self):
        cli = run_cli(LAB / "worksheet.csv")
        self.assertEqual(cli.returncode, 2)
        self.assertIn("Q01 x_score", cli.stderr)
        self.assertEqual(cli.stdout, "")

    def test_demo_matches_printed_solution(self):
        cli = run_cli("--demo")
        self.assertEqual(cli.returncode, 0, cli.stderr)
        example = ANSWERS.split("```text\n", 1)[1].split("```", 1)[0]
        self.assertEqual(cli.stdout, example)


class ContentTests(unittest.TestCase):
    def test_blank_sheets_and_paper_use_the_same_inputs(self):
        requests, answers, mapping = materials()
        for form, file in (("1", "worksheet.csv"), ("2", "worksheet-2.csv")):
            rows = read_rows(LAB / file, FIELDS)
            self.assertEqual(sum(mapping[q][f"form{form}_x"] == "A" for q in IDS), 4)
            for q, row in rows.items():
                self.assertEqual(row["form"], form)
                self.assertTrue(all(not row[k] for k in FIELDS[5:]))
                x = mapping[q][f"form{form}_x"]
                y = "A" if x == "B" else "B"
                self.assertEqual(row["request"], requests[q]["request"])
                self.assertEqual(row["response_x"], answers[q][x])
                self.assertEqual(row["response_y"], answers[q][y])
                if form == "1":
                    self.assertIn(f"### {q}　{row['request']}", DOC)
                    self.assertIn(f"- X　`{row['response_x']}`\n- Y　`{row['response_y']}`", DOC)
                    self.assertIn(f"| {q} | {x} | {y} |", DOC)

    def test_offline_page_input_and_export_schema(self):
        requests, responses, mapping = materials()
        embedded = json.loads(HTML.split('id="cases">', 1)[1].split("</script>", 1)[0])
        expected = [
            dict(id=q, question=requests[q]["request"], a=responses[q]["A"],
                 b=responses[q]["B"], x=mapping[q]["form1_x"])
            for q in IDS
        ]
        self.assertEqual(embedded, expected)
        fields = json.loads(HTML.split("const fields = ", 1)[1].split(";", 1)[0])
        self.assertEqual(tuple(fields), FIELDS)
        self.assertNotRegex(HTML, r'(?:src|href)="https?://')

    def test_reference_table_instructions(self):
        for q, pair in load_ratings(REFERENCE).items():
            self.assertIn(f"| {q} | {pair.a.score} | {pair.b.score} | {pair.rule} | {pair.reason} |", ANSWERS)

    def test_local_markdown_links(self):
        for entry in ("README.md", "ROADMAP.md", "CONTRIBUTING.md", "CHANGELOG.md",
                      "docs", "labs", "solutions", "extras", "data", "templates",
                      "references", "LICENSES", "projects", "tests"):
            item = ROOT / entry
            for path in ([item] if item.is_file() else item.rglob("*.md")):
                text = path.read_text(encoding="utf-8")
                for link in re.findall(r"\]\(([^)]+)\)", text):
                    if link.startswith("https://"):
                        continue
                    rel, _, anchor = link.partition("#")
                    target = (path.parent / rel).resolve() if rel else path
                    self.assertTrue(target.is_file(), f"{path} -> {link}")
                    if anchor:
                        self.assertIn(f'id="{anchor}"', target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
