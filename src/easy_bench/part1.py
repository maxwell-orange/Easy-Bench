"""第一篇共用实验入口。只读固定材料和本地作业，输出可重复核对的统计。"""

import argparse
import csv
from collections import Counter
from pathlib import Path

from . import scenarios

ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = ("01-foundations", "02-leaderboards", "03-rubrics", "04-datasets")
FIELDS = ("id", "choice", "reason")


def read(path, fields=None):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if fields and reader.fieldnames != list(fields):
            raise ValueError("表头须为 " + ",".join(fields))
        result = list(reader)
    if not result or any(None in r or None in r.values() for r in result):
        raise ValueError(f"{path.name} 为空或列数不符")
    return result


def lesson(ch):
    return scenarios.build(ch, lambda name: read(ROOT / "data" / name))


def load(path, spec):
    answers = {}
    expected = {task["id"] for task in spec["tasks"]}
    for row in read(path, FIELDS):
        q = row["id"]
        if q not in expected or q in answers:
            raise ValueError(f"{q} 编号未知或重复")
        if row["choice"] not in spec["options"]:
            raise ValueError(f"{q} 请从工作纸的可选项中选择")
        if not row["reason"].strip():
            raise ValueError(f"{q} 需要填写理由")
        answers[q] = row["choice"]
    if expected != answers.keys():
        raise ValueError("缺少 " + "、".join(sorted(expected - answers.keys())))
    return answers


def summarize(ch, spec, labels):
    counts = Counter(labels.values())
    result = ["　".join(
        f"{name} 分 × {counts[name]}" if ch == 3 and name != "严重"
        else f"{name} × {counts[name]}" for name in spec["options"]
    )]
    if ch == 1:
        result.extend(f"{task['id']}　{scenarios.contrast(task['record'])[1]}"
                      for task in spec["tasks"])
    if ch == 2:
        for task in spec["tasks"]:
            q = task["id"]
            verdict, detail = scenarios.comparability(task["record"])
            if verdict == labels[q] == "可直接比较":
                result.append(f"{q}　{detail}")
            else:
                result.append(f"{q}　暂不计算差值")
    if ch == 3:
        total = sum(0 if v == "严重" else int(v) for v in labels.values())
        flags = [k for k, v in sorted(labels.items()) if v == "严重"]
        result.extend([f"总分 {total}/{2 * len(labels)}", "严重错误　" + ("、".join(flags) or "无")])
    if ch == 4:
        cases, splits = scenarios.split_rows(spec["tasks"], labels)
        result.append(f"拟保留 {len(cases)} 题，开发 {sum(r['split']=='dev' for r in splits)} 题，"
                      f"教学保留 {sum(r['split']=='practice_holdout' for r in splits)} 题")
        issues = scenarios.audit(cases, splits, spec["rules"])
        result.extend(issues or ["结构检查通过。仍需逐题核实证据和语义。"])
    return "\n".join(result)


def main(ch):
    parser = argparse.ArgumentParser(description="Easy-Bench 第一篇 · 第 %02d 章" % ch)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("file", type=Path, nargs="?", help="导出的判断表 CSV")
    source.add_argument("--demo", action="store_true", help="用参考判分演示")
    parser.add_argument("--compare", action="store_true", help="显示和参考不同的标签")
    if ch == 3:
        parser.add_argument("--before", type=Path, help="第一轮判分 CSV")
    if ch == 4:
        source.add_argument("--audit", nargs=2, type=Path, metavar=("CASES", "MANIFEST"),
                            help="核对清理后的样本与切分清单")
    args = parser.parse_args()
    if not args.file and (args.compare or getattr(args, "before", None)):
        parser.error("对照选项需要提供自己的作业")
    try:
        spec = lesson(ch)
        if getattr(args, "audit", None):
            cases, splits = (read(p, fields) for p, fields in zip(
                args.audit, (scenarios.CASE_FIELDS, scenarios.SPLIT_FIELDS)))
            problems = scenarios.audit(cases, splits, spec["rules"])
            if problems:
                raise ValueError(" / ".join(problems))
            print("结构检查通过 · 24 题 / 12 家族 / 开发 16 题 / 教学保留 8 题。请继续人工复核。")
            return
        key = ROOT / "solutions" / CHAPTERS[ch - 1] / "judgments.csv"
        labels = load(key if args.demo else args.file, spec)
        lines = ["教学模拟 · " + ("参考判分" if args.demo else "你的作业"), summarize(ch, spec, labels)]
        if getattr(args, "before", None):
            first = load(args.before, spec)
            changes = [f"{k} {first[k]}→{labels[k]}" for k in sorted(labels) if first[k] != labels[k]]
            lines.append("改判　" + ("、".join(changes) or "无"))
        if args.compare:
            ref = load(key, spec)
            delta = [f"{k} {labels[k]}→参考 {ref[k]}" for k in sorted(labels) if labels[k] != ref[k]]
            lines.append("待复核　" + ("、".join(delta) or "选择与参考一致"))
            lines.append("理由请结合原始材料自行复核。")
        print("\n".join(lines))
    except (ValueError, OSError, csv.Error, KeyError) as err:
        parser.error(str(err))
