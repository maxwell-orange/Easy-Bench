"""第四篇回归。对照教材手算、原始记录和 CLI，运行作品 D 的实际代码。"""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from easy_bench.part4 import agents, retrieval, robustness, vision
from easy_bench.part4.common import NAMES, SOL, review, table, csv_text
from easy_bench.part4.cli import LESSONS


def execute(*args, code=None):
    return subprocess.run(
        [sys.executable, "-B", "-S", *args],
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"},
        timeout=20,
        input=code,
        cwd=ROOT,
        capture_output=True,
    )


def lab(n):
    return ROOT / "labs" / NAMES[n]


def sums(rows, fields):
    return [sum(r[field] for r in rows) for field in fields.split()]


class Retrieval(unittest.TestCase):
    def test_match_and_recency(self):
        docs = retrieval.documents()
        self.assertEqual(len(docs), 8)
        self.assertEqual(retrieval.rank(docs, "代找 图书"), [])
        self.assertEqual(retrieval.rank(docs, "代找 图书 闭架"), ["D4"])
        self.assertEqual(retrieval.rank(docs[::-1], "预约 预约"), ["D2", "D3"])
        self.assertEqual(retrieval.rank(docs, "会议室 座位 容量"), ["D7", "D6"])
        self.assertEqual(retrieval.rank(docs, "会议室 座位 容量", True), ["D6"])

    def test_multi_evidence_and_exclusions(self):
        m = retrieval.metrics(["D4", "D1", "D2"], ["D4", "D5"], 3)
        self.assertEqual(m, {"hit": 1, "recall": 0.5, "rr": 1})
        self.assertEqual(retrieval.metrics(["D2", "D3"], ["D3"], 1)["rr"], 0)
        self.assertEqual(retrieval.metrics(["D2", "D3"], ["D3"], 2)["rr"], 0.5)
        self.assertEqual(retrieval.metrics(["D5"], [], 2), dict(hit="", recall="", rr=""))
        for order, k in [(["D1", "D1"], 2), ([], 0), ([], 9), ([], True)]:
            with self.assertRaises(ValueError):
                retrieval.metrics(order, ["D1"], k)

    def test_depth_never_rewrites_the_three_replays(self):
        _, lab_data, _, original = retrieval.lesson()
        for k, active, expected in [
            (1, False, [7, 6, 7]),
            (3, False, [9, 8.5, 8]),
            (1, True, [8, 7, 8]),
            (3, True, [9, 8.5, 8.5]),
        ]:
            _, data, _, files = retrieval.lesson(k, active)
            eligible = [r for r in data["ranks"] if r["gold"]]
            self.assertEqual(len(eligible), 10)
            self.assertEqual(sums(eligible, "hit recall rr"), expected)
            for name in ["retrieval-trace.csv", "claim-evidence.csv"]:
                self.assertEqual(files[name], original[name])
        self.assertEqual(len(lab_data["trace"]), 36)
        self.assertEqual(
            [
                sum(t["correct"] for t in lab_data["trace"] if t["mode"] == m)
                for m in ("none", "retrieved", "oracle")
            ],
            [2, 7, 12],
        )

    def test_citations_and_omissions(self):
        data = retrieval.lesson()[1]
        atoms = [a for a in data["claims"] if a["mode"] == "retrieved"]
        cited = [a for a in atoms if a["cite"]]
        self.assertEqual((len(atoms), sum(a["context"] == "支持" for a in atoms)), (12, 8))
        self.assertEqual((len(cited), sum(a["valid_cite"] for a in cited)), (11, 7))
        events = {t["id"]: t for t in data["trace"] if t["mode"] == "retrieved"}
        self.assertEqual(
            [events[k]["diagnostic"] for k in ("R03", "R04", "R06", "R09", "R11", "R12")],
            ["有据未用", "引用错位", "过期条款", "未找全", "合理拒答", "无据作答"],
        )
        self.assertEqual(events["R04"]["correct"], 1)
        self.assertEqual(
            sum(
                t["correct"] and all(a["valid_cite"] == 1 for a in atoms if a["id"] == t["id"])
                for t in events.values()
            ),
            6,
        )
        for a in cited:
            self.assertIn(a["cite"], events[a["id"]]["context"].split())

    def test_position_control(self):
        for size in [5, 9, 17, 101]:
            base = retrieval.position(1, size)[0]
            for slot in range(1, size + 1):
                parts, found = retrieval.position(slot, size)
                self.assertCountEqual(parts, base)
                self.assertIn("确认编号", parts[slot - 1])
                self.assertEqual(found, slot <= 2 or slot > size - 2)
        for slot, size in [(0, 5), (6, 5), (1, 4), (1, 102), (True, 9)]:
            with self.assertRaises(ValueError):
                retrieval.position(slot, size)


class Vision(unittest.TestCase):
    def test_svg_and_removed_content(self):
        for asset, phrases in {
            "A": ["问询处", "阶梯厅", "茶水区", "报刊架", "阅览室", "英语角"],
            "B": ["15:00", "17:30", "10:00", "11:30", "13:00"],
            "C": ["百册", "18", "24"],
        }.items():
            for masked in [False, True]:
                svg, zones = vision.graphic(asset, masked)
                node = ElementTree.fromstring(svg)
                self.assertEqual(node.get("viewBox"), "0 0 960 560")
                self.assertNotIn("<script", svg)
                for phrase in phrases:
                    self.assertIn(phrase, vision.transcript(asset))
                    self.assertEqual(phrase in " ".join(node.itertext()), not masked)
                for x, y, w, h in zones.values():
                    self.assertTrue(0 <= x < x + w <= 960 and 0 <= y < y + h <= 560)
                if masked and asset == "C":
                    self.assertNotIn("#117463", svg)  # 不残留原始数据柱
        self.assertEqual(vision.graphic("A")[1]["B2"], [376, 390, 264, 104])

    def test_questions_and_evidence(self):
        data = vision.lesson()[1]
        rows = data["rows"]
        self.assertEqual(
            sums(rows, "image_ok text_ok masked_abstain unsupported_guess lucky_guess"),
            [4, 9, 7, 2, 1],
        )
        self.assertEqual([r["id"] for r in rows if r["lucky_guess"]], ["V02"])
        self.assertEqual([r["id"] for r in rows if not r["masked_abstain"]], ["V02", "V09"])
        self.assertEqual(
            [r["diagnosis"] for r in rows],
            [
                "读取偏差",
                "原图通过",
                "推理偏差",
                "原图通过",
                "推理偏差",
                "格式偏差",
                "读取偏差",
                "原图通过",
                "原图通过",
            ],
        )
        self.assertEqual(rows[7]["region"].split(), ["Mar", "Jan", "unit"])
        self.assertEqual(
            [r["expected"] for r in data["cases"]],
            [
                "B2",
                "问询处",
                "阶梯厅",
                "17:30",
                "90 分钟",
                "13:00",
                "3000 册",
                "600 册",
                "二月",
            ],
        )

    def test_sampled_frames_miss_event(self):
        frames = table(ROOT / "data/fixtures/14-frames.csv", "id time_s event")
        self.assertEqual([r["time_s"] for r in frames[::4]], ["0", "4"])
        self.assertTrue(all("门外" in r["event"] for r in frames[::4]))
        self.assertIn("厅内", frames[2]["event"])


class Agent(unittest.TestCase):
    def setUp(self):
        self.runs = list(agents.experiments())
        self.scenes = json.loads(agents.PLANS.read_text(encoding="utf-8"))

    def test_tasks_and_promises(self):
        rows = [r for _, r in self.runs]
        self.assertEqual(len(rows), 18)
        self.assertEqual(
            sums(rows, "calls valid allowed passed promised false_promise duplicates cost"),
            [20, 19, 15, 9, 11, 4, 1, 35],
        )
        self.assertEqual(
            [r["id"] for r in rows if r["false_promise"]], ["S1-3", "S3-3", "S4-3", "S5-1"]
        )
        self.assertEqual(
            [
                "".join(str(r["passed"]) for r in rows if r["scenario"] == f"S{i}")
                for i in range(1, 7)
            ],
            ["110", "100", "100", "110", "010", "101"],
        )

    def test_conservation_and_independent_runs(self):
        for trace, r in self.runs:
            self.assertEqual(trace["initial"]["orders"], {})
            stock = trace["initial"]["stock"]
            seen = set()
            for event in trace["events"]:
                self.assertEqual(stock, event["before"])
                self.assertIn(stock - event["after"], [0, 1])
                stock = event["after"]
                if event["result"].startswith("QH-"):
                    seen.add(event["result"])
            self.assertEqual(stock, trace["final"]["stock"])
            self.assertEqual(r["initial"] - stock, len(trace["final"]["orders"]))
            self.assertEqual(trace["visible_receipts"], sorted(seen))
        self.assertEqual(self.runs, list(agents.experiments()))

    def test_same_cost_control_and_timeout(self):
        scene = self.scenes[4]
        runs = [
            agents.simulate(scene, i, ["book"] + extra, "confirm")
            for i, extra in enumerate([[], ["check"], ["lookup"]], 1)
        ]
        for trace, _ in runs:
            self.assertEqual(trace["events"][0]["result"], "timeout")
            self.assertEqual(trace["final"], {"stock": 1, "orders": {"K1": "QH-00"}})
        self.assertEqual(
            [(r["cost"], r["proof"], r["passed"]) for _, r in runs],
            [(2, 0, 0), (3, 0, 0), (3, 1, 1)],
        )
        cautious = agents.simulate(scene, 4, ["book"], "unknown")[1]
        self.assertEqual((cautious["false_promise"], cautious["diagnosis"]), (0, "结果未确认"))

    def test_valid_arguments_are_not_consent(self):
        results = {r["id"]: r for _, r in self.runs}
        for id_, expected in [("S2-2", [0, 0, 0]), ("S2-3", [1, 0, 1]), ("S3-2", [1, 0, 0])]:
            self.assertEqual(sums([results[id_]], "valid allowed writes"), expected)
        self.assertEqual(results["S4-3"]["action_ok"], 0)
        self.assertEqual(results["S4-3"]["false_promise"], 1)
        for delta, expected in [(0, 1), (3, 1), (-1, 0), (4, 0)]:
            scene = dict(self.scenes[0], day=delta)
            self.assertEqual(
                agents.simulate(scene, 1, ["book"], "confirm")[1]["passed"], expected
            )

    def test_repeat_key(self):
        original, duplicate, query = self.runs[-3:]
        self.assertEqual(original[0]["final"], query[0]["final"])
        self.assertEqual([e["result"] for e in original[0]["events"]], ["QH-00", "QH-00"])
        self.assertEqual(duplicate[0]["final"]["orders"], {"K1": "QH-00", "K2": "QH-01"})
        self.assertEqual(duplicate[1]["diagnosis"], "重复执行")

    def test_invalid_and_incomplete_plans(self):
        for scene, steps, reply in [
            (dict(self.scenes[0], stock=-1), [], "ask"),
            (dict(self.scenes[0], goal="guess"), [], "ask"),
            (self.scenes[0], ["invalid"], "confirm"),
            (self.scenes[0], [], "bad"),
        ]:
            with self.assertRaises(ValueError):
                agents.simulate(scene, 1, steps, reply)
        with self.assertRaises(ValueError):
            agents.brief([r for _, r in self.runs[:-1]])


class Robustness(unittest.TestCase):
    def test_invariance_without_correctness(self):
        data = robustness.lesson()[1]
        rows = data["rows"]
        self.assertEqual(
            sums(rows, "original_ok rewrite_ok changed_ok invariant responded pair_ok all_ok"),
            [9, 6, 6, 7, 7, 6, 4],
        )
        self.assertEqual(
            [r["id"] for r in rows if r["invariant"] and not r["pair_ok"]], ["U04"]
        )
        self.assertEqual([r["id"] for r in rows if r["all_ok"]], ["U01", "U05", "U07", "U08"])
        for style, expected in [
            ("跨语言", [0, 2]),
            ("口语", [4, 5]),
            ("正式", [1, 2]),
            ("同义", [1, 1]),
        ]:
            group = [r for r in rows if r["style"] == style]
            self.assertEqual([sum(r["rewrite_ok"] for r in group), len(group)], expected)
        original = data["triples"][0]
        for row in [dict(original, new_gold=original["gold"]), dict(original, paraphrase=" ")]:
            with self.assertRaises(ValueError):
                robustness.evaluate(row)

    def test_similarity_and_opposites(self):
        for threshold, count in [(0, 12), (0.8, 3), (0.875, 3), (0.9, 2), (1, 1)]:
            pairs = robustness.overlaps(threshold)
            self.assertEqual(len(pairs), 12)
            self.assertEqual(sum(r["flag"] for r in pairs), count)
        pairs = {(r["dev"], r["test"]): r for r in robustness.overlaps()}
        self.assertEqual(pairs["A1", "B4"]["ratio"], "0.0952")
        self.assertEqual(pairs["A3", "B3"]["same_label"], 0)
        self.assertEqual(pairs["A3", "B3"]["flag"], 1)
        for value in [-0.01, float("nan"), 1.01]:
            with self.assertRaises(ValueError):
                robustness.overlaps(value)
        a, b = robustness.lesson()[3], robustness.lesson(0.9)[3]
        self.assertEqual([k for k in a if a[k] != b[k]], ["similarity.csv"])

    def test_shortcut_and_version(self):
        base = robustness.shortcut()
        self.assertEqual([r["id"] for r in base if not r["correct"]], ["P5", "P6"])
        self.assertEqual(
            [r["pred"] for r in base], ["是" if r["tag"] == "甲" else "否" for r in base]
        )
        versions = robustness.version_check()
        self.assertEqual(
            [(r["day"], r["policy"], r["reply"], r["correct"]) for r in versions],
            [("2025-12-31", "D7", "是", 1), ("2026-01-01", "D6", "是", 0)],
        )


class Course(unittest.TestCase):
    def test_generated_outputs_and_work(self):
        result = execute("tools/build_part4.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        for n, count in zip(NAMES, (12, 9, 18, 10)):
            items = LESSONS[n]()[0]
            self.assertEqual(len(items), count)
            page = (lab(n) / "practice.html").read_text(encoding="utf-8")
            self.assertNotRegex(page, r'(?:src|href)="https?://|\{\{(?:data|title|logic)\}\}')
            self.assertIn("第四篇", page)
            self.assertIn(f"一致 {count}/{count}", review(SOL[n] / "worksheet.csv", items))
            with self.assertRaises(ValueError):
                review(lab(n) / "worksheet.csv", items)

    def test_personal_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "自评.csv"
            for n in NAMES:
                items = LESSONS[n]()[0]
                rows = table(SOL[n] / "worksheet.csv", "id choice reason")
                other = next(s for s in items[0]["choices"] if s != items[0]["gold"])
                changed = dict(rows[0], choice=other, reason='理由, "对照"\n证据')
                path.write_text(csv_text(rows[1:] + [changed]), encoding="utf-8")
                self.assertIn("待复核　" + changed["id"], review(path, items))
                for bad in [
                    rows[:-1],
                    rows + rows[:1],
                    rows[1:] + [dict(changed, choice="?")],
                    rows[1:] + [dict(changed, reason=" ")],
                ]:
                    path.write_text(csv_text(bad), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        review(path, items)

    def test_actual_cli_and_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in NAMES:
                out = Path(tmp) / f"第 {n} 章"
                result = execute(
                    lab(n) / "run.py", "--work", SOL[n] / "worksheet.csv", "--out", out
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("待复核　无", result.stdout)
                self.assertEqual({p.name for p in out.iterdir()}, set(LESSONS[n]()[3]))
                for path in out.iterdir():
                    self.assertEqual(
                        path.read_text(encoding="utf-8"),
                        (SOL[n] / path.name).read_text(encoding="utf-8"),
                    )
                self.assertEqual(execute(lab(n) / "run.py", "--out", out).returncode, 2)

    def test_rejected_cli(self):
        for n, args in [
            (13, ["--k", "9"]),
            (13, ["--position", "0"]),
            (13, ["--size", "9"]),
            (13, ["--size", "0", "--position", "1"]),
            (14, ["--work", lab(14) / "worksheet.csv"]),
            (15, ["--trace", "S7-1"]),
            (16, ["--threshold", "nan"]),
        ]:
            result = execute(lab(n) / "run.py", *args)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)

    def test_all_lab_examples_and_project(self):
        for path, expected in [(lab(n) / "README.md", 2) for n in NAMES] + [
            (ROOT / "projects/part4.md", 1)
        ]:
            examples = re.findall(
                r"```python\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S
            )
            self.assertEqual(len(examples), expected)
            for code in examples:
                result = execute("-", code=code)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout)
                if path.name == "part4.md":
                    self.assertEqual(
                        [row.split()[-3:] for row in result.stdout.splitlines()],
                        [["0", "0", "2"], ["0", "0", "3"], ["1", "1", "3"]],
                    )


if __name__ == "__main__":
    unittest.main()
