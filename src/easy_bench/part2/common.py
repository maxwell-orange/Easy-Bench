"""固定入口、CSV 校验与导出。优先报错而非悄悄丢行。"""
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/fixtures"
NAMES = {5: "05-agreement", 6: "06-metrics", 7: "07-uncertainty", 8: "08-runner"}
SOLS = {k: ROOT / "solutions" / v for k, v in NAMES.items()}
CASES = ROOT / "solutions/04-datasets/cases.csv"
SPLIT = CASES.with_name("split-manifest.csv")
CONFIG = ROOT / "data/manifests/08-replay.json"


def table(path, fields, keys=()):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != fields.split():
            raise ValueError(f"{path.name} 表头应为 {fields}")
        ids = set()
        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name} 第 {reader.line_num} 行列数不符")
            if keys:
                identity = tuple(row[k] for k in keys)
                if any(not s.strip() for s in identity) or identity in ids:
                    raise ValueError(f"{path.name} 编号为空或重复 {identity}")
                ids.add(identity)
            rows.append(row)
    if not rows:
        raise ValueError(f"{path.name} 无数据")
    return rows


def binary(x):
    if x not in ("0", "1"):
        raise ValueError(f"须明确填写 0 或 1，收到 {x!r}")
    return int(x)


def csv_text(rows):
    io_file = io.StringIO()
    w = csv.DictWriter(io_file, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return "\ufeff" + io_file.getvalue()


def json_text(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def export(folder, docs):
    """输出到新目录，避免误覆盖之前的作业。"""
    folder.mkdir(parents=True, exist_ok=False)
    for name, content in docs.items():
        (folder / name).write_text(content, encoding="utf-8", newline="\n")
