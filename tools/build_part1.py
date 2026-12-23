"""从同一份题面生成独立 HTML 和空白作业。--check 只校验，不写文件。"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part1 import ROOT, CHAPTERS, FIELDS, lesson, load, read
from easy_bench.scenarios import CASE_FIELDS, SPLIT_FIELDS
from easy_bench.notices import with_licenses


def artifacts():
    static = ROOT / "tools/part1"
    shell = with_licenses((static / "practice.html").read_text(encoding="utf-8"))
    for chapter, directory in enumerate(CHAPTERS, 1):
        spec = lesson(chapter)
        key = ROOT / "solutions" / directory / "judgments.csv"
        load(key, spec)
        spec["chapter"] = chapter
        spec["key"] = {row["id"]: row for row in read(key)}
        spec["fields"] = FIELDS
        if chapter == 4:
            spec.update(caseFields=CASE_FIELDS, splitFields=SPLIT_FIELDS)
        dest = ROOT / "labs" / directory
        text = json.dumps(spec, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        html = shell.replace("{{title}}", spec["title"]).replace("{{number}}", f"{chapter:02d}").replace("{{data}}", text)
        yield dest / "practice.html", html
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows((t["id"], "", "") for t in spec["tasks"])
        yield dest / "worksheet.csv", "\ufeff" + out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, content in artifacts():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"需重新生成 {path}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print("四章练习页和空白工作纸" + ("与源材料一致" if args.check else "已生成"))
