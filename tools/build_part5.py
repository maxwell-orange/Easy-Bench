"""从固定材料生成第五篇四页、工作纸、发布包及毕业示范包。"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part5.common import ROOT, SOL, NAMES, csv_text, table
from easy_bench.part5.cli import LESSONS
from easy_bench.part5.capstone import prepare
from easy_bench.notices import with_licenses

SRC = ROOT / "tools/part5"
TITLES = {
    17: "试测第一套基准",
    18: "两条流程，对得上吗？",
    19: "新版能进入灰度吗？",
    20: "毕业设计 · 独立判读与答辩",
}


def text(path):
    return path.read_text(encoding="utf-8")


def staged(source):
    """仅在第 20 章启用冻结门槛。共用答题脚本变化时检查挂载点。"""
    hooks = {
        "  move(0,false);": "  freezePanel();move(0,false);",
        "  index=i; const q=questions[i];": "  if(!gate(i))return;index=i; const q=questions[i];",
        '  $("prev").disabled=index===0;': """
  Array.from($("nav").children).forEach((b,i)=>b.disabled=frozen?i<16:i>=16);
  $("prev").disabled=index===(frozen?16:0);""",
        "move(0)};": "move(frozen?16:0)};",
        '  $("error").textContent="";': """  if(!frozen&&index===15)$("next").textContent=answers.slice(0,16).every(complete)?"准备冻结":"补做开发题";
  $("error").textContent="";""",
    }
    for marker, replacement in hooks.items():
        if source.count(marker) != 1:
            raise ValueError("共用题卡结构变更，请检查 " + marker)
        source = source.replace(marker, replacement)
    return source


def artifacts():
    shell = (
        text(ROOT / "tools/part1/practice.html").split("<main>")[0].replace("第一篇", "第五篇")
    )
    shell = with_licenses(shell + text(ROOT / "tools/part2/frame.html"))
    css = "\n".join(text(ROOT / f"tools/part{i}/practice.css") for i in [3, 4, 5])
    shell = shell.replace("</head>", "<style>\n" + css + "</style>\n</head>")
    base = text(ROOT / "tools/part3/practice.js")
    rules = table(ROOT / "data/qinghe/04-policy.csv", "id text", ["id"])
    for n, slug in NAMES.items():
        items, lab, _, files = LESSONS[n]()
        directory = ROOT / "labs" / slug
        for path, filled in [(directory, False), (SOL[n], True)]:
            yield (
                path / "worksheet.csv",
                csv_text(
                    [
                        dict(
                            id=q["id"],
                            choice=q["gold"] if filled else "",
                            reason=q["reason"] if filled else "",
                        )
                        for q in items
                    ]
                ),
            )
        folder = SOL[n] / "example" if n == 20 else SOL[n]
        for name, content in files.items():
            yield folder / name, content
        if n == 20:
            for name, content in prepare().items():
                if name != "worksheet.csv":
                    yield directory / name, content
        payload = json.dumps(
            dict(ch=n, items=items, lab=lab, rules=rules),
            ensure_ascii=False,
            separators=(",", ":"),
        ).replace("<", "\\u003c")
        logic = "\n".join(
            [
                staged(base) if n == 20 else base,
                text(ROOT / "tools/part4/common.js"),
                text(SRC / "common.js"),
                text(SRC / f"lab{n}.js"),
                "start();",
            ]
        )
        page = shell.replace("{{number}}", str(n)).replace("{{title}}", TITLES[n])
        yield (
            directory / "practice.html",
            page.replace("{{logic}}", logic).replace("{{data}}", payload),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, value in artifacts():
        if args.check:
            if not path.is_file() or text(path) != value:
                raise SystemExit("需核对 " + str(path))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf-8", newline="\n")
    print("第五篇实验与毕业作品" + ("一致" if args.check else "已生成"))
