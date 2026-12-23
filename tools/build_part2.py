"""由共用练习源文件生成第二篇的四份便携网页和可复算样例。"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part2 import agreement, metrics, paired, replay
from easy_bench.notices import with_licenses
from easy_bench.part2.common import ROOT, SOLS, NAMES, csv_text, table

SRC = ROOT / "tools/part2"
TITLES = {5: "两个人判得有多一致？", 6: "拒答越多，表现越好吗？",
          7: "同一批结果，两种抽法", 8: "同一批回答，分数为何变了？"}


def artifacts():
    questions = agreement.questions()
    events = metrics.events()
    pairs = paired.pairs()
    report, draws = paired.report(pairs)
    yield SOLS[6] / "metrics-sheet.csv", csv_text(metrics.evaluate(events)[1] + metrics.extra())
    yield SOLS[7] / "paired-diff.md", report
    yield SOLS[7] / "draws.csv", csv_text(draws)
    yield ROOT / "data/fixtures/07-indices.csv", csv_text([
        {k: r[k] for k in ("unit","draw","ids")} for r in draws])
    source = replay.inputs()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "replay"
        replay.run(source, out=folder)
        for name in replay.ARTIFACTS:
            yield SOLS[8] / name, (folder / name).read_text(encoding="utf-8")
    rules = table(ROOT / "data/qinghe/04-policy.csv", "id text", ["id"])
    info = {5: dict(rows=questions, reference=agreement.pair(), rules=rules[:5]), 6: events,
            7: pairs, 8: dict(cases=source[0], splits=source[1], history=source[2], cfg=source[3])}
    # 沿用第一篇的品牌和基础样式，成品无需本地服务或相对资源路径。
    shared = (ROOT / "tools/part1/practice.html").read_text(encoding="utf-8").split("<main>")[0]
    shared = shared.replace("第一篇", "第二篇")
    shell = with_licenses(shared + (SRC / "frame.html").read_text(encoding="utf-8"))
    for ch, folder in NAMES.items():
        page = shell.replace("{{title}}", TITLES[ch]).replace("{{number}}", f"{ch:02d}")
        payload = json.dumps(info[ch], ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        code = (SRC / f"lab{ch:02d}.js").read_text(encoding="utf-8")
        yield ROOT / "labs" / folder / "practice.html", page.replace("{{logic}}", code).replace("{{data}}", payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for target, text in artifacts():
        if args.check:
            saved = target.read_text(encoding="utf-8") if target.is_file() else ""
            if target.name == "run.json" and saved:
                # 参考文件记录生成时的实际解释器，允许学习者在其他版本复核。
                meta = json.loads(saved)
                if not meta.get("runtime"):
                    raise SystemExit("示范记录缺少运行环境")
                meta["runtime"] = json.loads(text)["runtime"]
                saved = json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if saved != text:
                raise SystemExit(f"请重新生成 {target}")
        else:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_text(text, encoding="utf-8", newline="\n")
    print("第二篇练习与示例" + ("一致" if args.check else "已生成"))
