"""第一篇课程材料、程序与参考答案的离线回归测试。"""

import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from easy_bench.part1 import CHAPTERS, FIELDS, lesson, load, read, summarize
from easy_bench.scenarios import audit, comparability, contrast, split_rows


def command(script, *args):
    return subprocess.run(
        [sys.executable, "-B", "-S", str(script), *args],
        cwd=ROOT, capture_output=True, encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"}, timeout=10,
    )


def lab(ch):
    return ROOT / "labs" / CHAPTERS[ch - 1]


def solution(ch):
    return ROOT / "solutions" / CHAPTERS[ch - 1]


def key(ch):
    return load(solution(ch) / "judgments.csv", lesson(ch))


def temporary_table(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        output = csv.DictWriter(f, fieldnames=FIELDS)
        output.writeheader()
        output.writerows(rows)


class Methods(unittest.TestCase):
    def test_only_receipt_can_change(self):
        rows = lesson(1)["tasks"]
        expected = key(1)
        for t in rows:
            self.assertEqual(contrast(t["record"])[0], expected[t["id"]])
        # 改回答不能改变对照条件。
        self.assertEqual(contrast(dict(rows[0]["record"], reply_b="未知"))[0], "对照成立")
        self.assertEqual(contrast(dict(rows[0]["record"], receipt_b=""))[0], "需要补证")

    def test_compare_no_imputation_and_no_mixed_protocol(self):
        spec = lesson(2)
        expected = key(2)
        for t in spec["tasks"]:
            self.assertEqual(comparability(t["record"])[0], expected[t["id"]])
        self.assertEqual(comparability(spec["tasks"][2]["record"])[1], "左减右 -35 个百分点")
        all_yes = dict.fromkeys(expected, "可直接比较")
        report = summarize(2, spec, all_yes)
        self.assertEqual(report.count("暂不计算差值"), 4)
        self.assertEqual(report.count("个百分点"), 2)

    def test_invalid_percent(self):
        sample = lesson(2)["tasks"][0]["record"]
        for value in ("NaN", "102", "-3", "abc"):
            with self.assertRaises(ValueError):
                comparability(dict(sample, value_a=value))

    def test_rubric_counts_and_severe(self):
        output = summarize(3, lesson(3), key(3))
        self.assertIn("9/24", output)
        self.assertIn("严重错误　A04", output)
        self.assertIn("0 分 × 5", output)
        self.assertIn("2 分 × 3", output)

    def test_rejudge_by_id_not_csv_position(self):
        with tempfile.TemporaryDirectory() as td:
            rows = read(solution(3) / "judgments.csv")
            rows[0].update(choice="0", reason='复核 "引号",\n第二行')
            before = Path(td) / "首轮 作业.csv"
            temporary_table(before, reversed(rows))
            result = command(lab(3) / "run.py", solution(3) / "judgments.csv",
                             "--before", before, "--compare")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("改判　A01 0→2", result.stdout)
            self.assertIn("选择与参考一致", result.stdout)

    def test_reject_malformed_work(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bad.csv"
            for chapter in range(1, 5):
                spec = lesson(chapter)
                rows = read(solution(chapter) / "judgments.csv")
                for bad in (rows[1:], rows + [rows[0]],
                            [dict(rows[0], reason="  ")] + rows[1:],
                            [dict(rows[0], choice="未判")] + rows[1:],
                            [dict(rows[0], id="X")] + rows[1:]):
                    temporary_table(path, bad)
                    with self.assertRaises(ValueError):
                        load(path, spec)


class DataIntegrity(unittest.TestCase):
    def setUp(self):
        spec = lesson(4)
        self.rules = spec["rules"]
        self.cases, self.splits = split_rows(spec["tasks"], key(4))

    def problems(self):
        return " ".join(audit(self.cases, self.splits, self.rules))

    def test_exact_cases_and_manifest(self):
        self.assertFalse(self.problems())
        self.assertEqual(self.cases, read(solution(4) / "cases.csv"))
        self.assertEqual(self.splits, read(solution(4) / "split-manifest.csv"))
        self.assertEqual(len(self.cases), 24)
        self.assertEqual(sum(r["split"] == "dev" for r in self.splits), 16)
        self.assertEqual(len(read(ROOT / "data/qinghe/04-inbox.csv")), 27)

    def test_old_prompts_survive(self):
        before = read(ROOT / "data/qinghe/00-cases.csv")
        self.assertEqual([(r["case_id"], r["request"]) for r in before],
                         [(r["case_id"], r["request"]) for r in self.cases[:8]])

    def test_split_leakage(self):
        self.splits[10]["split"] = "practice_holdout"
        self.assertIn("F03 跨集", self.problems())

    def test_family_swap_despite_balanced_counts(self):
        for table in [self.splits, self.cases]:
            table[8]["family_id"], table[9]["family_id"] = "F02", "F01"
        self.assertIn("意图家族不一致", self.problems())

    def test_missing_and_duplicate_cases(self):
        self.splits.pop()
        self.assertIn("一一对应", self.problems())
        self.cases.append(self.cases[0])
        self.assertIn("编号", self.problems())

    def test_unknown_rule_empty_answer_duplicate_prompt(self):
        self.cases[0]["evidence_id"] = "R3+R99"
        self.cases[1]["reference"] = " "
        self.cases[2]["request"] = "  " + self.cases[0]["request"].rstrip("？")
        message = self.problems()
        for issue in ("证据编号无效", "字段为空", "题面重复"):
            self.assertIn(issue, message)

    def test_audit_cli(self):
        result = command(lab(4) / "run.py", "--audit",
                         solution(4) / "cases.csv", solution(4) / "split-manifest.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("教学保留 8 题", result.stdout)
        failure = command(lab(4) / "run.py", "--audit",
                          ROOT / "data/qinghe/04-inbox.csv", solution(4) / "split-manifest.csv")
        self.assertEqual(failure.returncode, 2)
        self.assertNotIn("Traceback", failure.stderr)


class CourseFiles(unittest.TestCase):
    def test_generated_assets(self):
        result = command(ROOT / "tools/build_part1.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        for chapter, size in enumerate((6, 6, 12, 15), 1):
            page = (lab(chapter) / "practice.html").read_text(encoding="utf-8")
            data = json.loads(page.split('id="materials" type="application/json">')[1].split('</script>')[0])
            self.assertEqual(len(data["tasks"]), size)
            self.assertNotRegex(page, r'(?:src|href)="https?://')
            blank = read(lab(chapter) / "worksheet.csv", FIELDS)
            self.assertEqual([t["id"] for t in data["tasks"]], [t["id"] for t in blank])
            self.assertTrue(all(not t["reason"] and not t["choice"] for t in blank))

    def test_commands_and_missing_input(self):
        for ch in range(1, 5):
            ok = command(lab(ch) / "run.py", "--demo")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn(summarize(ch, lesson(ch), key(ch)), ok.stdout)
            invalid = command(lab(ch) / "run.py", lab(ch) / "worksheet.csv")
            self.assertEqual(invalid.returncode, 2)
            self.assertFalse(invalid.stdout)

    def test_published_code_examples(self):
        # 文档是本仓库内的教学源码，按章节提取固定的 Python 练习。
        checks = [("条件不符", "对照成立"), ("需要补证", "+30 个百分点"),
                  ("9 3 6", "A04"), ("[]", "F03 跨集")]
        for ch, expected in enumerate(checks, 1):
            text = (lab(ch) / "README.md").read_text(encoding="utf-8")
            blocks = re.findall(r"```python\n(.*?)\n```", text, re.S)
            self.assertEqual(len(blocks), 1)
            run = subprocess.run([sys.executable, "-B", "-S", "-"], cwd=ROOT,
                                 input=blocks[0], encoding="utf-8", capture_output=True,
                                 env={**os.environ, "PYTHONUTF8": "1"}, timeout=10)
            self.assertEqual(run.returncode, 0, run.stderr)
            for fragment in expected:
                self.assertIn(fragment, run.stdout)


if __name__ == "__main__":
    unittest.main()
