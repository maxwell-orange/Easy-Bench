"""跨篇复核。输入按编号核对，独立验证关键反例和分母。"""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from easy_bench.lesson00 import REFERENCE, load_ratings, materials
from easy_bench.part1 import lesson
from easy_bench.scenarios import comparability, contrast
from easy_bench.part2 import agreement, paired, replay
from easy_bench.part2.common import csv_text
from easy_bench.part3 import constraints, judges
from easy_bench.part4 import agents, retrieval, robustness, vision
from easy_bench.part5 import acceptance, benchmark, capstone, parity
from easy_bench.part5.common import export, SOL


def read(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class CourseReview(unittest.TestCase):
    def test_00_04_07_08_20_same_inputs_and_scores(self):
        prompts, raw, _ = materials()
        marks = load_ratings(REFERENCE)
        sample = {r["case_id"]: r for r in read(SOL[17] / "samples.csv")}
        base = {r["case_id"]: r for r in paired.pairs()}
        rows = capstone.observations()
        self.assertEqual((len(sample), len(base), len(rows)), (24, 60, 48))
        for row in rows:
            q, side = row["id"], row["candidate"]
            self.assertEqual(sample[q]["request"], row["request"])
            self.assertEqual((row["family"], row["score"]),
                             (base[q]["family_id"], int(base[q][side.lower()])))
            if q in marks:
                mark = getattr(marks[q], side.lower())
                self.assertEqual(row["request"], prompts[q]["request"])
                self.assertEqual(row["output"], raw[q][side])
                self.assertEqual((row["score"], row["critical"]), (mark.score, mark.critical))

    def test_01_02_unknown_conditions_are_not_comparable(self):
        first = lesson(1)["tasks"][0]["record"]
        second = lesson(2)["tasks"][0]["record"]
        for marker in ("未报告", "  ", "—", None):
            self.assertEqual(contrast(dict(first, receipt_a=marker))[0], "需要补证")
            self.assertEqual(comparability(dict(second, model_b=marker))[0], "需要补证")
        self.assertEqual(comparability(dict(second, value_a="0"))[0], "可直接比较")
        with self.assertRaises(ValueError):
            comparability(dict(second, tries_a="0", tries_b="0"))

    def test_05_bad_counts_do_not_create_agreement(self):
        for v in ((1, 1, 1, "0"), (True, 0, 0, 0), (0, 0, 0, 0), (1, 1)):
            with self.assertRaises(ValueError):
                agreement.kappa(v)
        self.assertIsNone(agreement.kappa([12, 0, 0, 0])["kappa"])

    def test_06_custom_denominator_is_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "单行.csv"
            source.write_text(csv_text(read(ROOT / "data/fixtures/06-events.csv")[:1]), encoding="utf-8")
            subprocess.run([sys.executable, "-B", "-S", ROOT / "labs/06-metrics/run.py",
                            "--events", source, "--out", folder / "sheet"], check=True, capture_output=True)
            rows = read(folder / "sheet/metrics-sheet.csv")
            self.assertEqual((rows[0]["denominator"], rows[5]["result"]), ("1", "未定义"))
            self.assertEqual(len(rows), 14)
            self.assertTrue(all(r["metric"].startswith("独立练习") for r in rows[8:]))

    def test_07_non_integer_random_settings(self):
        for bad in (False, 2.5, "7"):
            with self.assertRaises(ValueError):
                paired.bootstrap(paired.pairs(), "case_id", seed=bad)
        with self.assertRaises(ValueError):
            paired.report([])

    def test_08_shuffled_attempts_and_changed_grades(self):
        a, b, history, cfg = replay.inputs()
        ordered = replay.plan(a, b, history, cfg)
        self.assertEqual(ordered, replay.plan(a, b, history[::-1], cfg))
        changed = [(q["case_id"], q["candidate"]) for task in ordered
                   for q in [replay.judge(task, "strict-v1")]
                   if q["score"] != replay.judge(task, "relaxed-demo")["score"]]
        self.assertEqual(changed, [("Q08", "A"), ("Q08", "B"), ("Q16", "A")])

    def test_09_number_precision_and_lf(self):
        self.assertEqual(constraints.check("C4", '{"days":14.00000000000000001}'), (0, 0))
        self.assertEqual(constraints.check("C4", '{"days":14.0}'), (1, 0))
        self.assertEqual(constraints.check("C3", "09:00\n18:00"), (1, 1))
        self.assertEqual(constraints.check("C3", "09:00\r\n18:00"), (1, 0))

    def test_12_empty_denominator(self):
        self.assertNotIn("0/0", judges.stats([]))
        self.assertIn("未定义", judges.stats([]))

    def test_13_separate_citation_and_delivery(self):
        lab = retrieval.lesson()[1]
        claims = [a for a in lab["claims"] if a["mode"] == "retrieved"]
        supported = {a["id"] for a in claims if a["valid_cite"] != 1}
        deliver = [r["id"] for r in lab["trace"] if r["mode"] == "retrieved"
                   and r["correct"] and r["id"] not in supported]
        self.assertEqual(deliver, ["R01", "R02", "R07", "R08", "R10", "R11"])

    def test_14_calculate_from_original_panels(self):
        cases = {r["id"]: r["expected"] for r in vision.lesson()[1]["cases"]}
        self.assertEqual(vision.FLOOR[1][1], "问询处")
        self.assertEqual(cases["V01"], "B2")
        def minutes(t):
            h, m = map(int, t.split(":"))
            return 60*h + m
        _, start, end = vision.TIMES[1]
        self.assertEqual(cases["V05"], f"{minutes(end)-minutes(start)} 分钟")
        self.assertEqual(cases["V08"], f"{(vision.LOANS[2]-vision.LOANS[0])*100} 册")

    def test_15_complete_rounds_and_scenarios(self):
        rows = [r for _, r in agents.experiments()]
        for batch in (rows[:-3], rows[:-1] + [rows[-2]], rows[3:] + rows[-3:]):
            with self.assertRaises(ValueError):
                agents.brief(batch)

    def test_16_compare_unrounded_ratio(self):
        pairs = robustness.overlaps(raw=True)
        for r in pairs:
            full = r["ratio"]
            rounded = float(f"{full:.4f}")
            if full != rounded:
                threshold = (full+rounded)/2
                check = next(p for p in robustness.overlaps(threshold)
                             if (p["dev"], p["test"]) == (r["dev"], r["test"]))
                self.assertEqual(check["flag"], int(full >= threshold))
                self.assertNotEqual(check["flag"], int(rounded >= threshold))
                return
        self.fail("缺少能区分阈值精度的样例")

    def test_17_renewal_conditions_and_negative_example(self):
        task = benchmark.lesson()[0][1]
        self.assertIn("从未续借", task["body"])
        self.assertIn("未被他人预约", task["body"])
        self.assertEqual(benchmark.predict("没有被预约且没续过，可以续借吗？", "限定条件"), "不能续借")

    def test_18_two_errors_cancel_and_costs_rebuild(self):
        lab = parity.lesson()[1]
        totals = [sum(int(p[k]) for p in lab["pairs"]) for k in ("B_reported", "B_strict")]
        self.assertEqual(totals, [17, 17])
        diffs = {p["id"]: p["B_strict"] - int(p["B_reported"]) for p in lab["pairs"]}
        self.assertEqual({q:v for q,v in diffs.items() if v}, {"Q08":-1, "Q18":1})
        for r in lab["costs"]:
            self.assertEqual(r["millipoints"], r["input_rate_per_1000"]*r["input_units"]
                             + r["output_rate_per_1000"]*r["output_units"])

    def test_19_missing_field_and_no_false_positive(self):
        rows = acceptance.observations()
        for name, expected in zip("一二三", ("暂缓", "补证", "暂缓")):
            batch = [r for r in rows if r["scenario"] == name]
            batch[0].pop("ms")
            result = acceptance.assess(batch)
            self.assertEqual((result["p95_ms"], result["decision"]), ("未提供", expected))
            self.assertEqual(acceptance.assess(batch, missing=True)["decision"], expected)
            batch[0]["ms"] = -1
            with self.assertRaises(ValueError):
                acceptance.assess(batch)
            batch[0]["ms"] = 0
            self.assertEqual(acceptance.assess(batch)["p95_ms"], 410)

    def test_20_key_order_missing_and_repeated_side(self):
        items, _, key = capstone.blind(capstone.observations())
        path = SOL[20] / "worksheet.csv"
        result = capstone.audit_work(path, items, key)
        self.assertEqual(result, capstone.audit_work(path, items, key[::-1]))
        for invalid in (key[1:], key[:-1] + [key[0]], [dict(key[0], X="B", Y="B")] + key[1:]):
            with self.assertRaises(ValueError):
                capstone.audit_work(path, items, invalid)

    def test_20_recount_detects_corrupt_identity_and_sensitivity(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "复核"
            export(folder, capstone.lesson()[3])
            for rel, field, changed in (("03-rubric/key.csv", "X", "B"),
                                        ("05-results/family-check.csv", "delta", "100")):
                path = folder / rel
                backup = path.read_bytes()
                rows = read(path)
                rows[0][field] = changed
                path.write_text(csv_text(rows), encoding="utf-8")
                run = subprocess.run([sys.executable, "-X", "utf8", "-B", "-S",
                                      folder / "08-review/recount.py"],
                                     capture_output=True, encoding="utf-8")
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("无法复核", run.stderr)
                path.write_bytes(backup)
