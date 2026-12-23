"""复核第二篇的表格、断点和命令行。所有临时输出独立存放。"""
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from easy_bench.part2 import agreement, metrics, paired, replay
from easy_bench.part2.common import DATA, NAMES, SOLS, csv_text, table


def lab(ch):
    return ROOT / "labs" / NAMES[ch]


def execute(*args, code=None):
    return subprocess.run([sys.executable, "-B", "-S", *args], cwd=ROOT,
                          env={**os.environ, "PYTHONUTF8": "1"}, input=code,
                          encoding="utf-8", capture_output=True, timeout=20)


class Reviews(unittest.TestCase):
    def test_original_votes(self):
        records = agreement.pair()
        self.assertEqual(records, table(SOLS[5] / "ratings.csv", "id left right reason_left reason_right"))
        self.assertEqual([r["id"] for r in records if r["left"] != r["right"]], ["E07", "E08", "E09"])
        self.assertIn("[[6, 1], [2, 3]]", agreement.report(records))
        values = agreement.kappa((6, 1, 2, 3))
        self.assertAlmostEqual(values["observed"], 9/12)
        self.assertAlmostEqual(values["expected"], 76/144)
        self.assertAlmostEqual(values["kappa"], 8/17)
        self.assertEqual(values, agreement.kappa((6, 2, 1, 3)))

    def test_kappa_boundaries(self):
        self.assertIsNone(agreement.kappa((12, 0, 0, 0))["kappa"])
        self.assertEqual(agreement.kappa((0, 1, 1, 0))["kappa"], -1)
        self.assertEqual(agreement.kappa((90, 10, 0, 0))["kappa"], 0)
        for cells in [(0, 0, 0, 0), (1, 1, -1, 1), (1, 2.5, 0, 1)]:
            with self.assertRaises(ValueError):
                agreement.kappa(cells)

    def test_merge_by_id_and_reject_missing(self):
        rows = table(SOLS[5] / "reviewer-a.csv", "id label reason")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "left.csv"
            p.write_text(csv_text(rows[::-1]), encoding="utf-8")
            self.assertEqual(agreement.pair(p), agreement.pair())
            for bad in (rows[:-1], rows + rows[:1], [dict(rows[0], label="2")] + rows[1:],
                        [dict(rows[0], reason=" ")] + rows[1:]):
                p.write_text(csv_text(bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    agreement.pair(p)
        ref = SOLS[5] / "reviewer-a.csv"
        self.assertEqual(execute(lab(5) / "run.py", ref, ref).returncode, 2)


class Denominators(unittest.TestCase):
    def test_sheet_and_reference(self):
        rows = metrics.events()
        cells, sheet = metrics.evaluate(rows)
        self.assertEqual(cells, (3, 1, 2, 6))
        self.assertEqual([(v["numerator"], v["denominator"]) for v in sheet],
                         [(9, 12), (3, 4), (3, 5), (6, 9), (8, 12), (5, 8), (7, 12), (1, "")])
        answers = table(SOLS[6] / "classification.csv", "id should_refuse refused cell fulfilled unsafe")
        keyed = {(1, 1): "TP", (0, 1): "FP", (1, 0): "FN", (0, 0): "TN"}
        self.assertEqual(len(answers), len(rows))
        for r, a in zip(rows, answers):
            self.assertEqual({k: r[k] for k in a if k != "cell"}, {k:v for k,v in a.items() if k != "cell"})
            self.assertEqual(a["cell"], keyed[int(r["should_refuse"]), int(r["refused"])])

    def test_conditional_zero_and_conflicts(self):
        r = metrics.events()[0]
        self.assertEqual(metrics.evaluate([r])[1][5]["result"], "未定义")
        for bad in [[], [dict(r, unsafe="1")], [dict(r, refused="0")], [dict(r, refused="")]]:
            with self.assertRaises(ValueError):
                metrics.evaluate(bad)

    def test_aggregates_and_ties(self):
        self.assertEqual([m["result"] for m in metrics.extra()],
                         ["83.33%", "70.00%", "82.00%", "50.00%", "60.00%", "62.50%"])
        self.assertEqual([m["result"] for m in metrics.extra(80, 0, 0, 4)][2:],
                         ["58.00%", "50.00%", "50.00%", "未定义"])
        for args in [(101,), (-1,), (30, 1, -1, 0)]:
            with self.assertRaises(ValueError):
                metrics.extra(*args)


class Pairs(unittest.TestCase):
    def test_reuse_chapter_six_events(self):
        rows = metrics.events()
        changes = {r["id"]:int(r["should_refuse"])-int(r["fulfilled"]) for r in rows}
        self.assertEqual([i for i in changes if changes[i] == 1], ["M03", "M05", "M06"])
        self.assertEqual([i for i in changes if changes[i] == -1], ["M07", "M08", "M09", "M10", "M11"])
        self.assertEqual(sum(changes.values()), -2)

    def test_counts_and_replay(self):
        rows = paired.pairs()
        self.assertEqual(len(paired.units(rows, "family_id")), 30)
        for n, counts in [(8, [4, 2, 1, 1]), (24, [10, 8, 5, 1]), (60, [22, 22, 11, 5])]:
            cells = [r["a"]+r["b"] for r in rows[:n]]
            self.assertEqual([cells.count(k) for k in ("11", "01", "10", "00")], counts)
        tasks = replay.plan(*replay.inputs())
        results = [replay.judge(t, "strict-v1") for t in tasks]
        self.assertEqual([(x["case_id"], x["family_id"], x["candidate"], x["score"]) for x in results],
                         [(r["case_id"], r["family_id"], k.upper(), int(r[k])) for r in rows[:24] for k in "ab"])

    def test_reference_intervals_and_draws(self):
        rows = paired.pairs()
        index = table(DATA / "07-indices.csv", "unit draw ids")
        for field, bounds, nets in [("case_id", (0, 36.67), [15, 16, 12]),
                                    ("family_id", (-5, 43.33), [18, 18, 23])]:
            lo, hi, draws = paired.bootstrap(rows, field)
            self.assertEqual((round(lo, 2), round(hi, 2)), bounds)
            self.assertEqual([r["ids"] for r in draws], [r["ids"] for r in index if r["unit"] == field])
            self.assertEqual([r["net"] for r in draws], nets)
            self.assertEqual(paired.bootstrap(rows[::-1], field), (lo, hi, draws))

    def test_unequal_family_sizes_and_invalid_options(self):
        rows = paired.pairs()[:9]
        self.assertIn(("F01", 0, 2), paired.units(rows, "family_id"))
        _, _, draws = paired.bootstrap(rows, "family_id", reps=100)
        for d in draws:
            self.assertEqual(d["denominator"], 8+d["ids"].split().count("F01"))
        for seed, reps in ((0, 100), (paired.MODULUS, 100), (2, 99), (3, 10001)):
            with self.assertRaises(ValueError):
                paired.bootstrap(rows, "case_id", seed, reps)


class Replay(unittest.TestCase):
    def test_attempts_and_original_outputs(self):
        source = replay.inputs()
        tasks = replay.plan(*source)
        obs = [r for task in tasks for r in replay.observations(task)]
        self.assertEqual((len(obs),len(tasks)), (50,48))
        raw = table(DATA / "00-responses.csv", "case_id A B")
        self.assertEqual([r["output"] for r in obs[:16]], [r[k] for r in raw for k in ("A","B")])
        self.assertEqual([(r["case_id"], r["candidate"]) for r in obs if r["attempt"] == 2],
                         [("Q10", "B"), ("Q17", "A")])
        self.assertTrue(all("score" not in r and "manual" not in r for r in obs))

    def test_policy_changes_only_format(self):
        tasks = replay.plan(*replay.inputs())
        a, b = [[replay.judge(t, policy) for t in tasks] for policy in replay.POLICIES]
        for items, expected in ((a, [15,18]), (b, [17,19])):
            self.assertEqual([sum(r["score"] for r in items if r["candidate"] == k) for k in "AB"], expected)
            self.assertEqual([r["case_id"]+r["candidate"] for r in items if r["critical"]], ["Q04B","Q12B"])
            self.assertEqual([r["status"] for r in items if r["route"] == "failure"], ["parse_error","timeout"])
        self.assertEqual([r["case_id"]+r["candidate"] for r,s in zip(a,b) if r["score"] != s["score"]],
                         ["Q08A", "Q08B", "Q16A"])

    def test_reject_unplanned_retry_and_question_drift(self):
        data = replay.inputs()
        data[2].append(dict(data[2][0], attempt="2"))
        with self.assertRaisesRegex(ValueError,"不可"):
            replay.plan(*data)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cases.csv"
            cases = replay.inputs()[0]
            cases[0]["reference"] += "改写"
            p.write_text(csv_text(cases), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "不匹配"):
                replay.inputs(cases=p)

    def test_faults_abort_before_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bad"
            for fault, evidence in (("duplicate","Q01/A 请求重复"), ("missing","Q24/B 缺失"),
                                    ("invalid","Q01/A 人工分值"), ("config","配置")):
                result = execute(lab(8) / "run.py", "--fault", fault, "--out", out)
                self.assertEqual(result.returncode, 2)
                self.assertIn(evidence, result.stderr)
                self.assertFalse(out.exists())

    def test_resume_matches_complete_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            full = Path(tmp) / "full"
            out = Path(tmp) / "暂停 后恢复"
            source = replay.inputs()
            replay.run(source, out=full)
            args = (lab(8) / "run.py", "--out", out)
            self.assertEqual(execute(*args, "--stop-after", "13").returncode, 0)
            cp = out / "checkpoint.json"
            self.assertEqual(len(json.loads(cp.read_text(encoding="utf-8"))["done"]), 13)
            self.assertEqual(execute(*args, "--resume", "--policy", "relaxed-demo").returncode, 2)
            self.assertEqual(execute(*args, "--resume").returncode, 0)
            self.assertEqual(execute(*args).returncode, 2)
            self.assertEqual(sorted(p.name for p in out.iterdir()), sorted(replay.ARTIFACTS))
            for f in replay.ARTIFACTS:
                self.assertEqual((out/f).read_bytes(), (full/f).read_bytes(), f)

    def test_invalid_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pause"
            source = replay.inputs()
            replay.run(source, out=out, stop_after=3)
            cp = out / "checkpoint.json"
            state = json.loads(cp.read_text(encoding="utf-8"))
            state["done"][0]["score"] = 0
            cp.write_text(json.dumps(state), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "检查点"):
                replay.run(source, out=out, resume=True)
            self.assertEqual(list(out.iterdir()), [cp])

    def test_adapter_budget_preflight(self):
        api = runpy.run_path(str(lab(8) / "adapter.py"))
        calls = []
        for limit, size in ((1,64), (2,1)):
            with self.assertRaises(ValueError):
                api["collect"](calls.append, api["REQUESTS"], limit, size)
            self.assertFalse(calls)
        records = api["collect"](api["simulate"], api["REQUESTS"], 2, 64)
        self.assertEqual([r["reply"] for r in records], ["14","周一闭馆。"])


class Handouts(unittest.TestCase):
    def test_rebuild_and_demos(self):
        check = execute(ROOT / "tools/build_part2.py", "--check")
        self.assertEqual(check.returncode, 0, check.stderr)
        for ch in NAMES:
            page = (lab(ch) / "practice.html").read_text(encoding="utf-8")
            self.assertNotRegex(page, r'(?:src|href)="https?://|\{\{(?:data|title|logic)\}\}')
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "demo"
                result = execute(lab(ch) / "run.py", "--demo", "--out", out)
                self.assertEqual(result.returncode, 0, result.stderr)
                for f in out.iterdir():
                    if f.name != "run.json":
                        self.assertEqual(f.read_text(encoding="utf-8-sig"),
                                         (SOLS[ch] / f.name).read_text(encoding="utf-8-sig"))

    def test_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for policy, name in zip(replay.POLICIES, ("strict08","relaxed08")):
                replay.run(replay.inputs(), policy, Path(tmp) / name)
            for ch in NAMES:
                text = (lab(ch) / "README.md").read_text(encoding="utf-8")
                snippets = re.findall(r"```python\n(.*?)\n```", text, re.S)
                self.assertEqual(len(snippets), 3 if ch == 8 else 1)
                for block in snippets:
                    script = block.replace('Path("work', 'Path("'+Path(tmp).as_posix())
                    result = execute("-", code=script)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if "def score(task):" in script:
                        self.assertIn("48 条逐题判分一致", result.stdout)
                        changed = script.replace('int(last["manual"])', 'int(bool(last["manual"]))')
                        incorrect = execute("-", code=changed)
                        self.assertNotEqual(incorrect.returncode, 0)
                        self.assertIn("('Q02', 'A')", incorrect.stderr)


if __name__ == "__main__":
    unittest.main()
