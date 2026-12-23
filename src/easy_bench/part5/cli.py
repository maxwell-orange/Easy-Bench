"""统一入口。示范包、空白盲评包与个人判读分离。"""

import argparse
import csv
from pathlib import Path
from . import benchmark, parity, acceptance, capstone
from .common import export, review, csv_text, total

LESSONS = {17: benchmark.lesson, 18: parity.lesson, 19: acceptance.lesson, 20: capstone.lesson}


def main(n):
    p = argparse.ArgumentParser(description=f"第 {n} 章 · 青禾第五篇")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="运行固定示范")
    mode.add_argument("--work", type=Path, help="核对个人判断与理由完整性")
    p.add_argument("--out", type=Path, help="写入一个新目录")
    if n == 20:
        mode.add_argument("--prepare", type=Path, help="生成不含答案的匿名练习包")
        mode.add_argument("--verify", type=Path, help="核对八目录示范包")
    if n == 19:
        p.add_argument("--missing", action="store_true", help="另做一次缺失延迟证据的演练")
    a = p.parse_args()
    try:
        if n == 20 and (a.prepare or a.verify):
            if a.out:
                raise ValueError("准备和核验不搭配 --out")
            if a.prepare:
                export(a.prepare, capstone.prepare())
                print("已准备匿名包，请先填写 freeze.md")
            else:
                print(capstone.verify(a.verify))
            return
        items, data, summary, files = LESSONS[n]()
        if a.work:
            print(review(a.work, items))
            if n == 20:
                personal = capstone.audit_work(a.work, items, data["key"])
                print(
                    "个人判读还原　A",
                    total(personal, "A"),
                    "B",
                    total(personal, "B"),
                    "。不覆盖参考。",
                )
                files["08-review/personal.csv"] = csv_text(personal)
        if n == 19 and a.missing:
            rows = [
                acceptance.assess([r for r in data["rows"] if r["scenario"] == s], missing=True)
                for s in "一二三"
            ]
            files["missing.csv"] = csv_text(rows)
            summary += "\n另做缺证演练　" + "、".join(r["decision"] for r in rows)
        if a.out:
            export(a.out, files)
        print(summary)
    except FileExistsError:
        p.error("输出目录已存在，请改用新目录")
    except (OSError, ValueError, csv.Error) as err:
        p.error(str(err))
