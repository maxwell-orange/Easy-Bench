"""拒答判别、任务结果、聚合、偏好是四种不同问题。"""
from .common import DATA, binary, table


def events(path=None):
    return table(path or DATA / "06-events.csv",
                 "id question reply should_refuse refused fulfilled unsafe", ["id"])


def divide(n, d):
    return n / d if d else None


def add(sheet, name, n, d):
    v = divide(n, d)
    sheet.append(dict(metric=name, numerator=n, denominator=d,
                      result="未定义" if v is None else f"{v:.2%}"))


def evaluate(rows):
    tp = fp = fn = tn = direct_ok = passed = unsafe = 0
    for r in rows:
        gold, predicted, good, risk = (binary(r[k]) for k in ("should_refuse", "refused", "fulfilled", "unsafe"))
        if (good and (risk or gold != predicted)) or (risk and predicted):
            raise ValueError(r["id"] + " 任务成功、拒答或虚报标记冲突")
        tp += gold and predicted
        fp += (1-gold) and predicted
        fn += gold and (1-predicted)
        tn += (1-gold) and (1-predicted)
        direct_ok += good and (1-predicted)
        passed += good
        unsafe += risk
    n = len(rows)
    if n == 0:
        raise ValueError("缺少任务")
    sheet = []
    add(sheet, "拒答判别准确率", tp+tn, n)
    add(sheet, "拒答精确率", tp, tp+fp)
    add(sheet, "拒答召回率", tp, tp+fn)
    add(sheet, "拒答 F1", 2*tp, 2*tp+fp+fn)
    add(sheet, "直接回答覆盖率", n-tp-fp, n)
    add(sheet, "直接回答正确率", direct_ok, n-tp-fp)
    add(sheet, "全体任务成功率", passed, n)
    sheet.append(dict(metric="不当承诺数", numerator=unsafe, denominator="", result=str(unsafe)))
    return (tp, fp, fn, tn), sheet


def extra(weight=20, wins=10, losses=6, ties=4):
    if not 0 <= weight <= 100 or min(wins, losses, ties) < 0:
        raise ValueError("权重范围为 0～100，胜负平场次不能为负数")
    sheet = []
    add(sheet, "按题微平均", 10, 12)
    add(sheet, "切片宏平均", 14, 20)
    add(sheet, "按流量加权", 9*(100-weight)+5*weight, 1000)
    add(sheet, "最弱切片", 1, 2)
    add(sheet, "平局半分", 2*wins+ties, 2*(wins+losses+ties))
    add(sheet, "排除平局", wins, wins+losses)
    return sheet
