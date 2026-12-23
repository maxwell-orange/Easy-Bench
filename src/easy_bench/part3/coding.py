"""只执行本仓库内公开编写的示范函数。空输入一律返回 False。"""
from math import comb
from .common import read, question, csv_text


def p1(used, booked):
    return used == 0 and booked is False


def p2(used, booked):
    return used == 0


def p3(used, booked):
    return booked is False


def p4(used, booked):
    if used is None or booked is None:
        return False
    return not booked and used == 0


def p5(used, booked):
    return not used and not booked


CANDIDATES = {"P1":p1, "P2":p2, "P3":p3, "P4":p4, "P5":p5}


def pass_k(n, c, k):
    if any(type(x) is not int for x in (n, c, k)) or not (n >= k >= 1 and 0 <= c <= n):
        raise ValueError("需要整数 n≥k≥1 且 0≤c≤n")
    return 1 - comb(n-c, k)/comb(n,k)


def matrix():
    tests = read("11-tests.csv","id used booked expected purpose")
    rows = []
    for t in tests:
        used = {"0":0,"1":1,"":None}[t["used"]]
        booked = {"0":False,"1":True,"":None}[t["booked"]]
        results = {name:func(used,booked) for name,func in CANDIDATES.items()}
        if not all(type(x) is bool for x in results.values()):
            raise ValueError("必须显式返回布尔结果")
        rows.append(dict(t, **{name:int(v) for name,v in results.items()}))
    return rows


def survivors(rows):
    if not rows:
        raise ValueError("至少选择一项测试")
    return [name for name in CANDIDATES if all(str(r[name])==r["expected"] for r in rows)]


def report(rows, k):
    passed = survivors(rows)
    n,c = len(CANDIDATES),len(passed)
    lines = ["# 续借函数的测试报告", "", f"有效候选 {n} 个，完整通过 {c} 个（{'、'.join(passed) or '无'}）。",
             f"纳入用例　{'、'.join(t['id'] for t in rows)}。", "",
             f"pass@{k} = 1 − C({n-c}, {k}) / C({n}, {k}) = {pass_k(n,c,k):.2%}。",
             "环境启动失败单列。按相同条件重跑后，P4 仍然只计一个候选。"]
    return "\n".join(lines)+"\n"


def lesson(k=2, selected=None):
    rows = matrix()
    ids = [r["id"] for r in rows]
    if selected is None:
        selected = ids
    if not selected or not set(selected)<=set(ids) or len(set(selected))!=len(selected):
        raise ValueError("请提供互不重复的 T1～T6")
    tests = [r for r in rows if r["id"] in selected]
    items = []
    for r in rows:
        failures = [s for s in CANDIDATES if str(r[s])!=r["expected"]]
        items.append(question(r["id"], r["purpose"],"已续借次数　"+(r["used"] or "未知")+
                              "\n他人已预约　"+{"0":"否","1":"是","":"未知"}[r["booked"]],
                              ["允许","不允许"],"允许" if r["expected"]=="1" else "不允许",
                              "仅明确未续且确认无人预约时放行。失败实现　"+("、".join(failures) or "无")+"。"))
    md = report(tests,k)
    logs = read("11-environment.csv","trace candidate status reason", ["trace"])
    return items,dict(rows=rows, logs=logs), md, {"test-matrix.csv":csv_text(tests),"pass-at-k.md":md}
