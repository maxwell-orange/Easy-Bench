"""第 00 章。读取两种工作纸，校验原回答，按题号还原助手身份。"""

import csv
from pathlib import Path

from .scoring import Pair, Rating

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
REFERENCE = ROOT / "solutions/00-start/ratings.csv"
IDS = tuple(f"Q{i:02d}" for i in range(1, 9))
FIELDS = (
    "form", "case_id", "request", "response_x", "response_y", "x_score",
    "y_score", "x_critical", "y_critical", "rule_id", "reason",
)


def read_rows(path: Path, fields: tuple[str, ...]) -> dict[str, dict[str, str]]:
    """按题号读取。拒绝列错位和缺题，不根据行号猜测配对关系。"""
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(fields):
            raise ValueError(f"{path.name} 表头不匹配。请使用原始工作纸和 UTF-8 逗号分隔的 CSV")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name} 第 {reader.line_num} 行列数不符")
            q = row["case_id"]
            if q not in IDS:
                raise ValueError(f"第 {reader.line_num} 行题号无效，请检查 Q01 至 Q08")
            if q in rows:
                raise ValueError(f"{q} 题号重复（第 {reader.line_num} 行）")
            rows[q] = row
    missing = set(IDS) - rows.keys()
    if missing:
        raise ValueError("缺少题目 " + "、".join(sorted(missing)))
    return rows


def materials():
    cases = read_rows(DATA / "qinghe/00-cases.csv", ("case_id", "request"))
    answers = read_rows(DATA / "fixtures/00-responses.csv", ("case_id", "A", "B"))
    order = read_rows(DATA / "manifests/00-order.csv", ("case_id", "form1_x", "form2_x"))
    for q in IDS:
        if {order[q]["form1_x"], order[q]["form2_x"]} != {"A", "B"}:
            raise ValueError(f"{q} 身份映射有误")
    return cases, answers, order


def read_pair(row, x_is_a: bool) -> Pair:
    def rating(side):
        keys = (f"{side}_score", f"{side}_critical")
        for key in keys:
            if row[key] not in ("0", "1"):
                raise ValueError(f"{key} 请明确填写 0 或 1，不可留空")
        return Rating(*(int(row[k]) for k in keys))

    x, y = rating("x"), rating("y")
    rule, reason = row["rule_id"].strip(), row["reason"].strip()
    if rule not in {"R1", "R2", "R3", "R4", "R5"}:
        raise ValueError("rule_id 请选择 R1 到 R5 中的一条")
    if not reason:
        raise ValueError("reason 需要一句判分理由")
    a, b = (x, y) if x_is_a else (y, x)
    return Pair(a, b, rule, reason)


def load_ratings(path: Path) -> dict[str, Pair]:
    rows = read_rows(path, FIELDS)
    cases, answers, order = materials()
    form = rows[IDS[0]]["form"]
    if form not in ("1", "2"):
        raise ValueError("Q01 套号 form 必须是 1 或 2")
    result = {}
    for q in IDS:
        row = rows[q]
        if row["form"] != form:
            raise ValueError(f"{q} 套号不一致，请勿混用两套题")
        x = order[q][f"form{form}_x"]
        y = "B" if x == "A" else "A"
        if (row["request"], row["response_x"], row["response_y"]) != (
            cases[q]["request"], answers[q][x], answers[q][y]
        ):
            raise ValueError(f"{q} 原题或回答与第 {form} 套不符，请核对套号和前五列")
        try:
            result[q] = read_pair(row, x == "A")
        except ValueError as err:
            raise ValueError(f"{q} {err}") from err
    return result


def compare(pairs: dict[str, Pair]) -> str:
    """仅应用户明确要求打开参考答案。自由文本理由交由人判断。"""
    reference = load_ratings(REFERENCE)
    lines = []
    for q, pair in sorted(pairs.items()):
        ref = reference[q]
        different = []
        for name, got, want in (("A", pair.a, ref.a), ("B", pair.b, ref.b)):
            if got.score != want.score:
                different.append(f"{name} 得分")
            if got.critical != want.critical:
                different.append(f"{name} 严重标记")
        if pair.rule != ref.rule:
            different.append("主要规则")
        if different:
            lines.append(f"{q} 需复核　{'、'.join(different)}")
    if not lines:
        lines.append("得分、严重标记和主要规则均与参考一致")
    return "\n".join(lines + ["文字理由请自行对照参考解析。"])
