"""第五篇。独立预期、异常输入、真实 CLI、毕业包搬迁和复核。"""

from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from easy_bench.part5 import acceptance as ac, benchmark as bm, capstone as cap, parity as pt
from easy_bench.part5.common import NAMES, SOL, cases, total, csv_text, table, review, p95
from easy_bench.part5.cli import LESSONS


def lab(n):
    return ROOT / "labs" / NAMES[n]


def execute(*args, code=None, cwd=ROOT):
    return subprocess.run(
        [sys.executable, "-B", "-S", *args],
        cwd=cwd,
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"},
        capture_output=True,
        input=code,
        timeout=20,
    )


class Benchmark(unittest.TestCase):
    def test_split_and_quota(self):
        rows = cases()
        self.assertEqual(
            Counter(r["section"] for r in rows),
            {"馆规": 8, "预约": 4, "缺证与格式": 4, "场馆": 8},
        )
        self.assertEqual(Counter(r["split"] for r in rows), {"dev": 16, "practice_holdout": 8})
        self.assertEqual(len({(r["family_id"], r["split"]) for r in rows}), 12)
        self.assertEqual([r["case_id"] for r in rows], [f"Q{i:02}" for i in range(1, 25)])

    def test_exact_baselines(self):
        data = bm.lesson()[1]
        self.assertEqual(len(data["logs"]), 72)
        for name, expected in zip(bm.BASELINES, [(2, 2, 0), (13, 7, 6), (21, 15, 6)]):
            self.assertEqual(
                tuple(
                    r["passed"]
                    for r in data["summary"]
                    if r["baseline"] == name
                    and r["scope"] in ("全部", "dev", "practice_holdout")
                ),
                expected,
            )
        self.assertEqual(
            [r["id"] for r in data["stats"] if r["passed"] == 0], ["Q05", "Q20", "Q24"]
        )
        self.assertEqual([r["id"] for r in data["stats"] if r["passed"] == 3], ["Q06", "Q14"])
        self.assertEqual(total(data["stats"], "gap"), 8)

    def test_predictions_do_not_use_answer_key(self):
        row = cases()[2]
        before = bm.baseline([row])
        after = bm.baseline([dict(row, reference="另一份规范")])
        self.assertEqual([r["output"] for r in before], [r["output"] for r in after])
        self.assertEqual(total(after, "correct"), 0)
        self.assertEqual(bm.predict("超时仍无回执", "限定条件"), "尚未确认，请查预约记录")
        with self.assertRaises(ValueError):
            bm.predict("提问", "未知方法")


class Parity(unittest.TestCase):
    def setUp(self):
        self.ids = [r["case_id"] for r in cases()[:20]]
        self.log = pt.attempts("A")

    def test_order_and_retry(self):
        grouped = pt.group(self.log, self.ids)
        self.assertEqual(grouped, pt.group(self.log[::-1], self.ids))
        self.assertEqual(len(grouped), 20)
        self.assertEqual(len(self.log), 21)
        a = pt.billing("A", grouped["Q03"], (2, 6))
        self.assertEqual(
            (a["input_units"], a["output_units"], a["millipoints"]), (206, 13, 490)
        )
        self.assertEqual((a["first_ms"], a["ms"]), (266, 425))

    def test_reject_incomplete_logs(self):
        first, *tail = self.log
        for damaged in [
            tail,
            self.log + self.log[:1],
            [r for r in self.log if r["status"] != "rate_limit"],
            [dict(first, id="Q21")] + tail,
            [dict(first, raw="")] + tail,
            [dict(first, first_ms="800")] + tail,
            [dict(first, input_units="-2")] + tail,
            [dict(first, reported="3")] + tail,
            [dict(first, attempt="2")] + self.log,
        ]:
            with self.assertRaises(ValueError):
                pt.group(damaged, self.ids)
        with self.assertRaises(ValueError):
            pt.group(self.log, self.ids + self.ids[:1])

    def test_two_errors_cancel(self):
        data = pt.lesson()[1]
        rows = data["pairs"]
        self.assertEqual(
            [r["id"] for r in rows if r["diagnosis"] != "一致"], ["Q08", "Q12", "Q18", "Q20"]
        )
        self.assertEqual(
            [int(r["B_reported"]) - r["B_strict"] for r in (rows[7], rows[17])], [1, -1]
        )
        self.assertEqual([r["id"] for r in rows if r["A_strict"] != r["B_strict"]], ["Q12"])
        self.assertEqual(
            [total(rows, k) for k in ["A_reported", "A_strict", "B_reported", "B_strict"]],
            [18, 18, 17, 17],
        )

    def test_totals_timeout_and_p95(self):
        data = pt.lesson()[1]
        for row, expected in zip(
            data["summary"],
            [("5.946", "0.3303", 6460, 425, "81.05"), ("3.193", "0.1878", 5700, 385, "56.05")],
        ):
            self.assertEqual(
                tuple(
                    row[k]
                    for k in ["points", "per_success", "total_ms", "p95_ms", "mean_first_ms"]
                ),
                expected,
            )
            self.assertEqual((row["tasks"], row["calls"], row["first_n"]), (20, 21, 19))
        self.assertEqual(p95(range(1, 21)), 19)
        for row in data["costs"][-2:]:
            self.assertEqual(
                (row["status"], row["ms"], row["first_ms"], row["correct"]),
                ("timeout", 1500, "", 0),
            )
            self.assertGreater(row["millipoints"], 0)
        with self.assertRaises(ValueError):
            p95([])

    def test_zero_success_and_invalid_fees(self):
        grouped = pt.group(self.log, self.ids)
        self.assertEqual(
            pt.rollup([dict(pt.billing("A", grouped["Q20"], (2, 6)), correct=0)])[
                "per_success"
            ],
            "不可计算",
        )
        for fees in [(-1, 2), (101, 6), (2.1, 0), (False, 1)]:
            with self.assertRaises(ValueError):
                pt.billing("A", grouped["Q03"], fees)


class Review(unittest.TestCase):
    def setUp(self):
        self.batches = [[r for r in ac.observations() if r["scenario"] == s] for s in "一二三"]

    def test_decisions(self):
        results = [ac.assess(b) for b in self.batches]
        self.assertEqual([r["decision"] for r in results], ["暂缓", "准入小流量", "暂缓"])
        self.assertEqual([r["blocked"] for r in results], ["严重错误", "无", "预约通过"])
        self.assertEqual([r["booking"] for r in results], [3, 3, 0])
        self.assertEqual([r["p95_ms"] for r in results], [410] * 3)
        self.assertEqual([r["after"] for r in results], [20, 18, 20])

    def test_missing_data_and_known_failure(self):
        self.assertEqual(
            [ac.assess(b, missing=True)["decision"] for b in self.batches],
            ["暂缓", "补证", "暂缓"],
        )
        with self.assertRaises(ValueError):
            ac.assess(self.batches[0][:-1])
        with self.assertRaises(ValueError):
            ac.assess(self.batches[0][:-1] + self.batches[0][:1])

    def test_equal_boundary_and_extra_point(self):
        rows = [dict(r, new_points=10, ms=450) for r in self.batches[1]]
        rows[0]["new_points"] += 12
        self.assertEqual(ac.assess(rows)["decision"], "准入小流量")
        rows[0]["new_points"] += 1
        self.assertEqual(ac.assess(rows)["blocked"], "每成功成本")
        rows[0]["new_points"] = 10
        rows[0]["ms"] = rows[1]["ms"] = 451
        self.assertEqual(ac.assess(rows)["blocked"], "P95")

    def test_quality_floor_and_zero_success(self):
        rows = [dict(r, before=1) for r in self.batches[1]]
        self.assertEqual(ac.assess(rows)["blocked"], "完成率")
        self.assertEqual(ac.assess([dict(r, after=0) for r in rows])["per_success"], "不可计算")
        self.assertEqual(
            ac.assess(self.batches[1], dict(ac.LIMITS, cost=9))["decision"], "暂缓"
        )
        self.assertEqual(ac.LIMITS["cost"], 14)


class Capstone(unittest.TestCase):
    def setUp(self):
        self.items, self.data, self.brief, self.files = cap.lesson()

    def test_candidate_mapping_and_counts(self):
        rows = self.data["rows"]
        self.assertEqual((len(rows), total(rows, "attempts")), (48, 50))
        self.assertEqual(
            [(r["id"], r["candidate"]) for r in rows if r["status"] != "ok"],
            [("Q23", "A"), ("Q24", "B")],
        )
        self.assertEqual([r["id"] for r in rows if r["critical"]], ["Q04", "Q12"])
        self.assertEqual(
            [(r["points"], r["per_success"]) for r in self.data["costs"]],
            [(250, "16.67"), (200, "11.11")],
        )
        self.assertEqual(Counter(r["X"] for r in self.data["key"]), {"A": 12, "B": 12})
        self.assertEqual(sum(cap.WEIGHTS), 100)

    def test_all_paired_and_grouped_results(self):
        stats = self.data["stats"]
        self.assertEqual(
            [(r["n"], r["A"], r["B"]) for r in stats],
            [(24, 15, 18), (16, 10, 13), (8, 5, 5), (8, 6, 8), (4, 4, 2), (4, 0, 3), (8, 5, 5)],
        )
        self.assertEqual(
            [stats[0][k] for k in ("共同通过", "改善", "退步", "共同失败")], [10, 8, 5, 1]
        )
        self.assertEqual(
            [r["id"] for r in self.data["pairs"] if r["result"] == "退步"],
            ["Q04", "Q12", "Q19", "Q20", "Q24"],
        )
        groups = self.data["analysis"]
        self.assertEqual(len(groups), 12)
        self.assertEqual([r["removed"] for r in groups if not r["severe"]], ["F04"])
        self.assertEqual(
            {min(float(r["points"]) for r in groups), max(float(r["points"]) for r in groups)},
            {4.55, 22.73},
        )

    def test_pairing_requires_full_identifiers(self):
        rows = self.data["rows"]
        for bad in [rows[:-1], rows[1:] + rows[:1], rows[::-1]]:
            for check in [cap.pair, cap.blind]:
                with self.assertRaises(ValueError):
                    check(bad)

    def test_personal_review_and_reference_stay_separate(self):
        path = SOL[20] / "worksheet.csv"
        original = cap.audit_work(path, self.items, self.data["key"])
        self.assertEqual(
            (total(original, "A"), total(original, "B"), total(original, "review")), (15, 18, 0)
        )
        rows = table(path, "id choice reason")
        rows[1]["choice"] = "都通过"
        with tempfile.TemporaryDirectory() as td:
            changed = Path(td) / "原判.csv"
            changed.write_text(csv_text(rows[::-1]), encoding="utf-8")
            out = cap.audit_work(changed, self.items, self.data["key"])
            self.assertEqual(
                (total(out, "A"), total(out, "B"), total(out, "review")), (16, 18, 1)
            )
            self.assertEqual(cap.lesson()[3], self.files)

    def test_blind_kit(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "盲评"
            res = execute(lab(20) / "run.py", "--prepare", out)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(
                {p.name for p in out.iterdir()},
                {
                    "freeze.md",
                    "rules.csv",
                    "dev.csv",
                    "practice_holdout.csv",
                    "instructions.md",
                    "worksheet.csv",
                },
            )
            for split, count in [("dev", 16), ("practice_holdout", 8)]:
                rows = table(out / (split + ".csv"), "id split request X Y", ["id"])
                self.assertEqual(len(rows), count)
                self.assertTrue(all(r["split"] == split for r in rows))
            self.assertTrue(
                all(
                    not r["choice"] and not r["reason"]
                    for r in table(out / "worksheet.csv", "id choice reason")
                )
            )

    def test_control_and_external_package_recount(self):
        self.assertEqual(
            [(r["cost"], r["orders"], r["proof"], r["passed"]) for r in cap.control()],
            [(2, 1, 0, 0), (3, 1, 0, 0), (3, 1, 1, 1)],
        )
        with tempfile.TemporaryDirectory() as td:
            work = Path(td) / "异地 复核"
            shutil.copytree(SOL[20] / "example", work)
            self.assertEqual({p.name for p in work.iterdir()}, set(cap.PARTS))
            self.assertIn("一致", cap.verify(work))
            command = work / "08-review/recount.py"
            result = execute(command, cwd=td)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("A 15 B 18", result.stdout)
            path = work / "05-results/pairs.csv"
            rows = table(path, "id family split section A B critical_A critical_B result")
            rows[3]["B"] = "1"
            path.write_text(csv_text(rows), encoding="utf-8")
            result = execute(command, cwd=td)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Q04B", result.stderr)
            with self.assertRaisesRegex(ValueError, "pairs.csv"):
                cap.verify(work)


class Integration(unittest.TestCase):
    def test_generated_pages_and_blank_work(self):
        res = execute("tools/build_part5.py", "--check")
        self.assertEqual(res.returncode, 0, res.stderr)
        for n, count in zip(NAMES, [8, 20, 9, 24]):
            items = LESSONS[n]()[0]
            self.assertEqual(len(items), count)
            text = (lab(n) / "practice.html").read_text(encoding="utf-8")
            self.assertNotRegex(text, r'(?:src|href)="https?://|\{\{(?:data|title|logic)\}\}')
            self.assertIn("第五篇", text)
            self.assertEqual("function freezePanel" in text, n == 20)
            with self.assertRaises(ValueError):
                review(lab(n) / "worksheet.csv", items)
            self.assertIn("待复核　无", review(SOL[n] / "worksheet.csv", items))

    def test_published_examples(self):
        for path in [lab(n) / "README.md" for n in NAMES] + [ROOT / "projects/part5.md"]:
            snippets = re.findall(
                r"```python\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S
            )
            self.assertEqual(len(snippets), 1)
            result = execute("-", code=snippets[0])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout)

    def test_cli_exports(self):
        with tempfile.TemporaryDirectory() as td:
            for n in NAMES:
                folder = Path(td) / f"{n} 结果"
                run = execute(
                    lab(n) / "run.py", "--work", SOL[n] / "worksheet.csv", "--out", folder
                )
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn("待复核　无", run.stdout)
                base = SOL[20] / "example" if n == 20 else SOL[n]
                for name in LESSONS[n]()[3]:
                    self.assertEqual(
                        (folder / name).read_text(encoding="utf-8"),
                        (base / name).read_text(encoding="utf-8"),
                    )
                self.assertEqual(execute(lab(n) / "run.py", "--out", folder).returncode, 2)
                if n == 20:
                    self.assertTrue((folder / "08-review/personal.csv").is_file())
                    self.assertEqual(
                        execute(lab(n) / "run.py", "--verify", folder).returncode, 0
                    )

    def test_no_mixed_modes(self):
        self.assertEqual(execute(lab(20) / "run.py", "--demo", "--verify", "bad").returncode, 2)
        self.assertEqual(
            execute(lab(20) / "run.py", "--prepare", "bad", "--out", "bad").returncode, 2
        )
        self.assertEqual(
            execute(lab(19) / "run.py", "--work", lab(19) / "worksheet.csv").returncode, 2
        )


if __name__ == "__main__":
    unittest.main()
