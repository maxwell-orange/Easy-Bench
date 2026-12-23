"""复用已有读表和作业格式。每个实验返回题目、互动材料、简报与导出文件。"""

from ..part2.common import ROOT, table, csv_text, export
from ..part3.common import read, question, keyed, review

__all__ = [
    "ROOT",
    "table",
    "csv_text",
    "export",
    "read",
    "question",
    "keyed",
    "review",
    "NAMES",
    "SOL",
    "fraction",
]

NAMES = {13: "13-retrieval", 14: "14-vision", 15: "15-agents", 16: "16-robustness"}
SOL = {n: ROOT / "solutions" / name for n, name in NAMES.items()}


def fraction(n, d):
    return f"{n}/{d}（{n / d:.2%}）" if d else "未定义"
