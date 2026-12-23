"""第三篇离线页、工作纸与参考产物。--check 只比较，不写文件。"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part3.common import ROOT, NAMES, SOL, csv_text, table
from easy_bench.part3.cli import LESSONS
from easy_bench.part3.constraints import challenge
from easy_bench.notices import with_licenses

TITLES = {9:"内容对了，为什么没通过？",10:"换个顺序，答案还对吗？",
          11:"六个测试，谁真正通过？",12:"把左右对调，再看裁判怎么选"}
SRC = ROOT / "tools/part3"


def artifacts():
    base = (ROOT / "tools/part1/practice.html").read_text(encoding="utf-8").split("<main>")[0]
    shell = with_licenses(base.replace("第一篇","第三篇") + (ROOT/"tools/part2/frame.html").read_text(encoding="utf-8"))
    common = (SRC/"practice.js").read_text(encoding="utf-8")
    styles = (SRC/"practice.css").read_text(encoding="utf-8")
    shell = shell.replace("</head>","<style>\n"+styles+"</style>\n</head>")
    rules = table(ROOT / "data/qinghe/04-policy.csv","id text",["id"])
    for n, directory in NAMES.items():
        items, lab, _, docs = LESSONS[n]()
        if n==9:
            docs["check-results.csv"] = csv_text(challenge())
        if n==11:
            yield ROOT / "data/fixtures/11-log.csv", docs["test-matrix.csv"]
        for name,text in docs.items():
            yield SOL[n]/name, text
        path = ROOT / "labs" / directory
        yield path/"worksheet.csv",csv_text([dict(id=q["id"],choice="",reason="") for q in items])
        yield SOL[n]/"worksheet.csv",csv_text([dict(id=q["id"],choice=q["gold"],reason=q["reason"]) for q in items])
        data = dict(ch=n, rules=rules, items=items, lab=lab)
        source = json.dumps(data, ensure_ascii=False, separators=(",",":")).replace("<","\\u003c")
        code = common + "\n" + (SRC/f"lab{n:02d}.js").read_text(encoding="utf-8") + "\nstart();"
        page = shell.replace("{{number}}",f"{n:02d}").replace("{{title}}",TITLES[n])
        yield path/"practice.html",page.replace("{{logic}}",code).replace("{{data}}",source)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    check = parser.parse_args().check
    for path, text in artifacts():
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                raise SystemExit("内容不同，请核对 "+str(path))
        else:
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(text,encoding="utf-8",newline="\n")
    print("第三篇练习和参考文件"+("一致" if check else "已生成"))
