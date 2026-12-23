"""两位评审的名义二分类一致性。列联表按「通过、未通过」排列。"""
from .common import DATA, SOLS, binary, table


def kappa(cells):
    cells = tuple(cells)
    if len(cells) != 4 or any(type(v) is not int or v < 0 for v in cells) or not sum(cells):
        raise ValueError("四格须为非负整数且总数大于零")
    a, b, c, d = cells
    n = sum(cells)
    chance = (a+b)*(a+c) + (c+d)*(b+d)
    denom = n*n - chance
    return dict(n=n, observed=(a+d)/n, expected=chance/(n*n),
                kappa=((a+d)*n - chance)/denom if denom else None)


def questions():
    return table(DATA / "05-blind.csv", "id question reply", ["id"])


def read_review(path):
    rows = table(path, "id label reason", ["id"])
    ids = {r["id"] for r in questions()}
    if {r["id"] for r in rows} != ids:
        raise ValueError("请完成 E01～E12。缺失不等于未通过。")
    for r in rows:
        if not r["reason"].strip() or r["label"] not in ("0", "1"):
            raise ValueError(r["id"] + " 需要二元判定和理由")
    return {r["id"]: r for r in rows}


def pair(left=None, right=None):
    a = read_review(left or SOLS[5] / "reviewer-a.csv")
    b = read_review(right or SOLS[5] / "reviewer-b.csv")
    return [dict(id=i, left=a[i]["label"], right=b[i]["label"],
                 reason_left=a[i]["reason"], reason_right=b[i]["reason"]) for i in sorted(a)]


def report(rows):
    cells = [0, 0, 0, 0]
    differences = []
    for r in rows:
        x, y = binary(r["left"]), binary(r["right"])
        cells[(1-x)*2 + 1-y] += 1
        if x != y:
            differences.append(r["id"])
    result = kappa(cells)
    value = result["kappa"]
    coefficient = "未定义" if value is None else f"{value:.3f}"
    return (f"甲为行，乙为列　{[cells[:2], cells[2:]]}\n"
            f"观察一致率 {result['observed']:.2%}　期望一致率 {result['expected']:.2%}　κ {coefficient}\n"
            f"原始分歧　{'、'.join(differences) or '无'}")
