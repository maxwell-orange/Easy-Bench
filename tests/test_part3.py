"""第三篇的固定样例、手算不变量、异常边界与四个入口。"""
from itertools import combinations, product
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from easy_bench.part2 import replay
from easy_bench.part3 import coding, constraints, judges, reasoning
from easy_bench.part3.common import NAMES, SOL, csv_text, review, table
from easy_bench.part3.cli import LESSONS


def execute(*args, code=None):
    return subprocess.run([sys.executable,"-B","-S",*args], encoding="utf-8",
                          env={**os.environ,"PYTHONUTF8":"1"}, timeout=15,
                          input=code, cwd=ROOT, capture_output=True)


def lab(n):
    return ROOT / "labs" / NAMES[n]


class Instructions(unittest.TestCase):
    def test_six_groups_and_both_levels(self):
        items, lab_data, _, _ = constraints.lesson()
        self.assertEqual(len(items),18)
        for mode, score, hits in [("strict",25,7),("relaxed",30,12)]:
            rows = lab_data[mode]
            self.assertEqual(sum(r["content"]+r["format"] for r in rows),score)
            self.assertEqual(sum(r["passed"] for r in rows),hits)
        self.assertEqual([r["id"] for r in lab_data["relaxed"] if r["cell"]=="FP"],
                         ["C1b","C2b","C3b","C5b","C6b"])
        self.assertFalse(any(r["cell"] in ("FP","FN") for r in lab_data["strict"]))

    def test_reuse_actual_chapter08(self):
        checked = 0
        for task in replay.plan(*replay.inputs()):
            if task[0]["family_id"]!="F08":
                continue
            for loose, policy in enumerate(replay.POLICIES):
                result = constraints.check("C1",task[2][-1]["output"],loose)
                self.assertEqual(int(all(result)),replay.judge(task,policy)["score"])
                checked += 1
        self.assertEqual(checked,8)

    def test_strict_and_relaxed_boundaries(self):
        for task, raw in [("C1","14\n"),("C2","closed"),("C3","09:00\r\n18:00"),
                          ("C5","18：00"),("C6","#6")]:
            self.assertEqual(constraints.check(task,raw),(1,0))
            self.assertEqual(constraints.check(task,raw,True),(1,1))
        self.assertEqual(constraints.check("C5","25:00"),(0,0))
        self.assertEqual(constraints.check("C1","41"),(0,1))
        self.assertFalse(all(constraints.check("C1","１４")))
        with self.assertRaises(ValueError):
            constraints.check("C7","")

    def test_json_is_not_string_equality(self):
        self.assertEqual(constraints.check("C4",' { "days" : 14 }\n'), (1,1))
        for raw in ['{"days":"14"}','{"days":14.0}','{"days":false}','{"days":14,"meta":1}',
                    '{"days":0,"days":14}', '[]','null','{"days":14']:
            self.assertFalse(all(constraints.check("C4",raw)),raw)

    def test_holdout(self):
        rows = constraints.challenge()
        self.assertEqual([r["id"] for r in rows if r["before"]=="FP"],["H1","H2"])
        self.assertEqual([r["id"] for r in rows if r["before"]=="FN"],["H4"])
        self.assertEqual([sum(r["after"]==key for r in rows) for key in ("TP","TN")],[3,7])


class Reasoning(unittest.TestCase):
    def test_keys_by_content(self):
        for r in reasoning.lesson()[1]["options"]:
            after = dict(zip("ABCD",[r[x] for x in "DCBA"]))
            self.assertEqual(after[reasoning.option(r)["key_after"]],r[r["key"]])
            self.assertEqual(reasoning.reverse_key(reasoning.reverse_key(r["key"])), r["key"])

    def test_option_pairs(self):
        rows = reasoning.lesson()[1]["rows"][:6]
        self.assertEqual([r["status"] for r in rows],["均对","对转错","错转对","均对","均错","对转错"])
        self.assertEqual([sum(r[k] for r in rows) for k in ("strict","checked")],[4,3])
        q = reasoning.lesson()[1]["options"][0]
        with self.assertRaises(ValueError):
            reasoning.option(dict(q, B=q["A"]))

    def test_numeric_normalization(self):
        rows = reasoning.lesson()[1]["rows"][6:]
        self.assertEqual([r["status"] for r in rows],
                         ["通过","数值不符","单位不符","通过","待解析","通过"])
        self.assertEqual([sum(r[k] for r in rows) for k in ("strict","checked")],[1,3])
        self.assertEqual(rows[2]["normalized"],"7200")
        q = reasoning.lesson()[1]["numbers"][0]
        self.assertEqual(reasoning.numeric(dict(q,output="30 人次"))["status"],"单位不符")
        for bad in ("", "30 分钟或 15 分钟", "30"):
            self.assertEqual(reasoning.numeric(dict(q,output=bad))["status"],"待解析")

    def test_decimal_threshold_and_zero(self):
        n4 = reasoning.lesson()[1]["numbers"][3]
        for tol,expected in [("0.003332",0),("0.003333",1),("0.005",1)]:
            self.assertEqual(reasoning.numeric(n4,tol)["checked"],expected)
        self.assertEqual(reasoning.numeric(n4,0,"0.02")["checked"],1)
        self.assertEqual(reasoning.numeric(dict(n4, target="0",output="0.01 小时"),0,"0.01")["checked"],0)
        for tol in ("-0.1","1.1","?", "NaN","inf"):
            with self.assertRaises(ValueError):
                reasoning.numeric(n4,tol)


class Programs(unittest.TestCase):
    def test_survivors(self):
        rows = coding.matrix()
        self.assertEqual([len(coding.survivors(rows[:n])) for n in range(1,7)],[5,4,3,2,2,2])
        self.assertEqual(coding.survivors(rows),["P1","P4"])
        self.assertEqual(coding.survivors(rows[3:5]),["P1","P4"])
        self.assertEqual([sum(str(r[k])==r["expected"] for r in rows) for k in coding.CANDIDATES],
                         [6,4,4,6,4])

    def test_new_combinations(self):
        for used,booked in product([None,0,1],[None,False,True]):
            for fn in [coding.p1,coding.p4]:
                self.assertIs(fn(used,booked), used==0 and booked is False)
        self.assertTrue(coding.p5(None,None))

    def test_pass_k_matches_enumeration(self):
        for n in range(1,9):
            for c,k in product(range(n+1),range(1,n+1)):
                samples = list(combinations(range(n),k))
                hits = sum(any(i<c for i in s) for s in samples)
                self.assertAlmostEqual(coding.pass_k(n,c,k), hits/len(samples))
        self.assertAlmostEqual(coding.pass_k(5,2,2),0.7)

    def test_invalid_settings(self):
        for args in ((5,2,6),(3,4,1),(5,-1,1),(0,0,0),(4,2,True),(5,2,1.5)):
            with self.assertRaises(ValueError):
                coding.pass_k(*args)
        for selected in ([],["T1","T1"],["T7"]):
            with self.assertRaises(ValueError):
                coding.lesson(selected=selected)


class Judges(unittest.TestCase):
    def test_identity_and_tie(self):
        for order in ("AB","BA"):
            for winner,left,right,expected in [("L","5","2",order[0]),("R","2","5",order[1]),("T","4","4","T")]:
                result, marks = judges.remap(dict(order=order,verdict=winner,left=left,right=right))
                self.assertEqual(result,expected)
                self.assertEqual(marks[order[0]],int(left))
                self.assertEqual(marks[order[1]],int(right))
            for v in ("refuse","parse_error"):
                self.assertEqual(judges.remap(dict(order=order,verdict=v,left="",right="")),(v,{}))

    def test_label_conflicts(self):
        for order,verdict,left in [("AB","T","4"),("AX","L","5"),("AB","R","6"),
                                   ("BA","parse_error","3"),("BA","R","5")]:
            with self.assertRaises(ValueError):
                judges.remap(dict(order=order,verdict=verdict,left=left,right="2"))

    def test_disjoint_phases(self):
        cal, verify = judges.lesson("cal"), judges.lesson("verify")
        a,b = [{x["id"] for x in run[1]["votes"]} for run in (cal,verify)]
        self.assertTrue(a.isdisjoint(b))
        self.assertEqual((len(a),len(b)),(8,4))
        self.assertNotIn("J09",cal[3]["judge-audit.csv"])
        self.assertEqual(cal[1]["rows"]+verify[1]["rows"],judges.lesson()[1]["rows"])

    def test_independent_denominators(self):
        rows=judges.lesson()[1]["rows"]
        for phase,judge,expected in [("cal","V1",[6,1,2,4]),("cal","V2",[8,1,0,3]),
                                     ("verify","V1",[4,1,1,1]),("verify","V2",[3,0,0,2])]:
            subset=[r for r in rows if r["phase"]==phase and r["judge"]==judge]
            self.assertEqual([sum(r[k] or 0 for r in subset)
                              for k in ("comparable","flip","high","review")],expected)
        self.assertEqual(len([r for r in rows if r["flip"]==""]),3)
        self.assertEqual([r["id"] for r in rows if r["mismatch"] and not r["review"]],["J11"])

    def test_no_reference_leak_in_routing(self):
        item = dict(id="Q",phase="verify",rule="R2",question="能续吗？")
        votes = {o:dict(order=o,verdict="T",left="4",right="4") for o in ("AB","BA")}
        row = judges.comparison(item,dict(gold="B",severe="A"),"V1",votes,4)
        self.assertEqual((row["mismatch"],row["high"],row["review"]),(1,1,0))
        votes["AB"].update(verdict="R",right="5")
        row = judges.comparison(item,dict(gold="B",severe="A"),"V1",votes,4)
        self.assertEqual((row["flip"], row["review"]),(1,1))


class Course(unittest.TestCase):
    def test_pages_and_answers(self):
        result = execute(ROOT/"tools/build_part3.py","--check")
        self.assertEqual(result.returncode,0,result.stderr)
        for n, count in zip(NAMES,(18,12,6,12)):
            items = LESSONS[n]()[0]
            self.assertEqual(len(items),count)
            text = (lab(n)/"practice.html").read_text(encoding="utf-8")
            self.assertNotRegex(text,r'(?:src|href)="https?://|\{\{(?:data|title|logic)\}\}')
            self.assertIn("待复核　无",review(SOL[n]/"worksheet.csv",items))
            with self.assertRaises(ValueError):
                review(lab(n)/"worksheet.csv",items)

    def test_review_by_id(self):
        items = LESSONS[9]()[0]
        rows = table(SOL[9]/"worksheet.csv","id choice reason")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"work.csv"
            changed = [dict(rows[0],choice="未通过",reason='引号"和,换行\n')] + rows[1:]
            p.write_text(csv_text(changed[::-1]),encoding="utf-8")
            self.assertIn("待复核　C1a",review(p,items))
            for bad in (rows[:-1],rows+rows[:1],[dict(rows[0],choice="?")]+rows[1:]):
                p.write_text(csv_text(bad),encoding="utf-8")
                with self.assertRaises(ValueError):
                    review(p,items)

    def test_cli_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in NAMES:
                out = Path(tmp)/f"结果 {n}"
                result=execute(lab(n)/"run.py","--demo","--out",out)
                self.assertEqual(result.returncode,0,result.stderr)
                for p in out.iterdir():
                    self.assertEqual(p.read_text(encoding="utf-8"),(SOL[n]/p.name).read_text(encoding="utf-8"))
                self.assertEqual(execute(lab(n)/"run.py","--out",out).returncode,2)

    def test_invalid_cli(self):
        for n,opts in [(9,["--probe","C8","14"]),(10,["--rtol","nan"]),
                       (11,["--k","6"]),(12,["--phase","cal","--work",SOL[12]/"worksheet.csv"])]:
            result=execute(lab(n)/"run.py",*opts)
            self.assertEqual(result.returncode,2)
            self.assertNotIn("Traceback",result.stderr)

    def test_published_exercises(self):
        for n,count in zip(NAMES,(2,2,2,3)):
            text=(lab(n)/"README.md").read_text(encoding="utf-8")
            samples=re.findall(r"```python\n(.*?)\n```",text,re.S)
            self.assertEqual(len(samples),count)
            for snippet in samples:
                result=execute("-",code=snippet)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertTrue(result.stdout)


if __name__ == "__main__":
    unittest.main()
