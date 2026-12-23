"""沿用已有的题库、分区、个人作业格式与 CSV 导出。"""

from ..part2.common import ROOT, CASES, SPLIT, DATA, table, csv_text, json_text
from ..part3.common import question, review, keyed
from ..part2 import replay

NAMES = {17: "17-benchmark", 18: "18-parity", 19: "19-acceptance", 20: "20-capstone"}
SOL = {n: ROOT / "solutions" / slug for n, slug in NAMES.items()}
GROUPS = {
    "馆规": ["F01", "F02", "F03", "F07"],
    "预约": ["F04", "F05"],
    "缺证与格式": ["F06", "F08"],
    "场馆": ["F09", "F10", "F11", "F12"],
}
__all__ = [
    "ROOT",
    "CASES",
    "SPLIT",
    "DATA",
    "table",
    "csv_text",
    "json_text",
    "question",
    "review",
    "keyed",
    "NAMES",
    "SOL",
    "GROUPS",
    "cases",
    "export",
    "total",
    "p95",
    "workshop",
]


def cases():
    """复用第 04 章的分区，新增报告维度，不覆盖原切片。"""
    rows, parts, _, _ = replay.inputs()
    mapped = {f: g for g, families in GROUPS.items() for f in families}
    split = {r["case_id"]: r["split"] for r in parts}
    if len(split) != 24 or len(mapped) != 12:
        raise ValueError("本版需要 24 题与 12 个家族")
    out = []
    for r in rows:
        family = r["family_id"]
        expected = "dev" if family <= "F08" else "practice_holdout"
        if family not in mapped or split[r["case_id"]] != expected:
            raise ValueError("第 04 章切分有变化，请另立版本")
        out.append(dict(r, section=mapped[family], split=expected))
    return out


def total(rows, field):
    return sum(int(r[field]) for r in rows)


def p95(values):
    """最近秩，样本从小到大排序，取向上取整的 95% 位置。"""
    if not values:
        raise ValueError("没有耗时记录")
    return sorted(values)[(95 * len(values) + 99) // 100 - 1]


def workshop(n, options):
    rows = table(DATA / f"{n}-review.csv", "id title body choice reason", ["id"])
    if any(r["choice"] not in options or not r["reason"] for r in rows):
        raise ValueError("核对教学原判")
    return [
        question(r["id"], r["title"], r["body"], options, r["choice"], r["reason"])
        for r in rows
    ]


def export(folder, files):
    """只写入新建的作业目录，允许八个分区使用子目录。"""
    paths = [folder / name for name in files]
    if any(not path.resolve().is_relative_to(folder.resolve()) for path in paths):
        raise ValueError("输出必须在本轮目录内")
    folder.mkdir(parents=True, exist_ok=False)
    for path, text in zip(paths, files.values()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
