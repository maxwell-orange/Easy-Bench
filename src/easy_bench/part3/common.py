"""读取固定任务、核对标签、生成离线工作纸。复用第二篇 CSV 格式。"""
from ..part2.common import DATA, ROOT, table, csv_text, export

__all__ = ["DATA", "ROOT", "table", "csv_text", "export", "NAMES", "SOL",
           "read", "keyed", "review", "question"]

NAMES = {9: "09-constraints", 10: "10-reasoning", 11: "11-code", 12: "12-judges"}
SOL = {n: ROOT / "solutions" / name for n, name in NAMES.items()}


def read(file, fields, keys=("id",)):
    return table(DATA / file, fields, keys)


def keyed(rows, ids):
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows) or set(by_id) != set(ids):
        raise ValueError("缺少题号、重复题号或多出未知题号")
    return by_id


def review(path, items):
    rows = keyed(table(path, "id choice reason", ["id"]), [q["id"] for q in items])
    errors = []
    for item in items:
        r = rows[item["id"]]
        if r["choice"] not in item["choices"] or not r["reason"].strip():
            raise ValueError(r["id"]+" 需要有效选项与判定依据")
        if r["choice"] != item["gold"]:
            errors.append(r["id"])
    return f"与参考一致 {len(rows)-len(errors)}/{len(rows)}，待复核　{'、'.join(errors) or '无'}。理由请自行核对。"


def question(qid, title, body, choices, gold, reason):
    return dict(id=qid, title=title, body=body, choices=choices, gold=gold, reason=reason)
