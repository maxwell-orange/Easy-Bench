"""用相同的数据生成命令行参考、图版、个人作业表和单文件练习。"""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part4.common import NAMES, ROOT, SOL, table, csv_text
from easy_bench.part4.cli import LESSONS
from easy_bench.part4 import vision, retrieval
from easy_bench.notices import with_licenses

SRC = ROOT / "tools/part4"
TITLES = {
    13: "证据去哪儿了？",
    14: "看清了，还是猜对了？",
    15: "预约真的成功了吗？",
    16: "换句话问，结论还成立吗？",
}


def text(p):
    return p.read_text(encoding="utf-8")


def artifacts():
    shell = (
        text(ROOT / "tools/part1/practice.html").split("<main>")[0].replace("第一篇", "第四篇")
    )
    shell = with_licenses(shell + text(ROOT / "tools/part2/frame.html"))
    styles = text(ROOT / "tools/part3/practice.css") + text(SRC / "practice.css")
    shell = shell.replace("</head>", "<style>\n" + styles + "</style>\n</head>")
    base = text(ROOT / "tools/part3/practice.js")
    anchor = '  $("reason").value=answers[i].reason;refresh();'
    if base.count(anchor) != 1:
        raise ValueError("请核对共用题卡的绘图挂载位置")
    base = base.replace(anchor, "  if(chapter===14)drawQuestion(i);\n" + anchor)
    rules = table(ROOT / "data/qinghe/04-policy.csv", "id text", ["id"])
    for n, directory in NAMES.items():
        items, lab, _, docs = LESSONS[n]()
        if n == 13:
            lab["orders"] = [
                {
                    q["id"]: retrieval.rank(lab["docs"], q["query"], active)
                    for q in lab["queries"]
                }
                for active in [False, True]
            ]
        if n == 14:
            lab["art"] = {}
            alt = [
                "# 三张图版的等价文字", "",
                "文字条件独立使用，遮挡条件请勿同时提供。", "",
                "本章原创图版、遮挡版和文字转写采用 [CC BY-NC-SA 4.0](../../LICENSES/README.md)，"
                "生成图版的代码采用 [MIT](../../LICENSES/MIT.txt)。", "",
            ]
            for code in "ABC":
                labels = vision.transcript(code)
                version = {"text": labels}
                for mask, kind in ((False, "image"), (True, "masked")):
                    svg, _ = vision.graphic(code, mask)
                    version[kind] = svg
                    yield ROOT / f"data/visual/{code}-{kind}.svg", svg
                alt.extend(
                    [
                        "## 图版 " + code,
                        "",
                        f"[原图]({code}-image.svg) · [移除证据]({code}-masked.svg)",
                        "",
                        labels,
                        "",
                    ]
                )
                lab["art"][code] = version
            yield ROOT / "data/visual/README.md", "\n".join(alt)
        for name, s in docs.items():
            yield SOL[n] / name, s
        path = ROOT / "labs" / directory
        yield (
            path / "worksheet.csv",
            csv_text([dict(id=q["id"], choice="", reason="") for q in items]),
        )
        yield (
            SOL[n] / "worksheet.csv",
            csv_text([dict(id=q["id"], choice=q["gold"], reason=q["reason"]) for q in items]),
        )
        data = dict(ch=n, items=items, lab=lab, rules=rules)
        payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
            "<", "\\u003c"
        )
        code = (
            base
            + "\n"
            + text(SRC / "common.js")
            + "\n"
            + text(SRC / f"lab{n}.js")
            + "\nstart();"
        )
        page = shell.replace("{{number}}", str(n)).replace("{{title}}", TITLES[n])
        yield (
            path / "practice.html",
            page.replace("{{logic}}", code).replace("{{data}}", payload),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    for path, value in artifacts():
        if args.check:
            if not path.is_file() or text(path) != value:
                raise SystemExit("需要核对 " + str(path))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf-8", newline="\n")
    print("第四篇教材图版、参考与练习" + ("一致" if args.check else "已生成"))
