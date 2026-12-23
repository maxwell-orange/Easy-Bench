"""知识题使用选项内容配对，数值题单列解析、换算和容差。"""
from decimal import Decimal, InvalidOperation
import re
from .common import read, question, csv_text

LETTERS = "ABCD"
UNITS = {"分钟": ("时间",1), "小时": ("时间",60), "人次": ("人次",1), "个": ("个",1)}


def reverse_key(key):
    return LETTERS[3-LETTERS.index(key)]


def tolerance(raw):
    try:
        n = Decimal(str(raw))
    except InvalidOperation as err:
        raise ValueError("容差应为有限非负数") from err
    if not n.is_finite() or not 0 <= n <= 1:
        raise ValueError("本实验的容差范围为 0 至 1")
    return n


def numeric(row, atol="0.005", rtol="0.001"):
    a, r = tolerance(atol), tolerance(rtol)
    goal, unit = Decimal(row["target"]), row["unit"]
    threshold = max(a, abs(goal)*r) if row["id"] == "N4" else Decimal(0)
    text = row["output"]
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*(分钟|小时|人次|个)", text.strip())
    passed, normalized = 0, ""
    if not match:
        status = "待解析"
    else:
        value, source = Decimal(match[1]), match[2]
        if UNITS[source][0] != UNITS[unit][0]:
            status = "单位不符"
        else:
            canon = value * UNITS[source][1] / UNITS[unit][1]
            normalized = format(canon, "f")
            passed = int(abs(canon-goal) <= threshold)
            if passed:
                status = "通过"
            elif source != unit and value == goal:
                status = "单位不符"
            elif row["id"] == "N4":
                status = "超出容差"
            else:
                status = "数值不符"
    return dict(id=row["id"], kind="数值", key=row["target"]+" "+unit, key_after="",
                strict=int(text==row["target"]+" "+unit), checked=passed, normalized=normalized,
                tolerance=str(threshold), status=status)


def option(row):
    key, a, b = row["key"], row["original"], row["reversed"]
    if any(s not in list(LETTERS) for s in (key,a,b)) or len({row[k] for k in LETTERS}) != 4:
        raise ValueError("四个不同选项和有效的答案键缺一不可")
    new = reverse_key(key)
    hit, again = int(a == key), int(b == new)
    return dict(id=row["id"], kind="选择", key=key, key_after=new, strict=hit, checked=again,
                normalized=reverse_key(b), tolerance="",
                status={(1,1):"均对",(1,0):"对转错",(0,1):"错转对",(0,0):"均错"}[hit, again])


def lesson(atol="0.005", rtol="0.001"):
    quiz = read("10-options.csv", "id rule question A B C D key original reversed")
    math = read("10-numbers.csv", "id question target unit output reason")
    items, result = [], []
    for row in quiz:
        rec = option(row)
        result.append(rec)
        display = "\n".join(f"{label}　{row[src]}" for label,src in zip(LETTERS,LETTERS[::-1]))
        items.append(question(row["id"],row["question"]+"（逆序版）",display,list(LETTERS), rec["key_after"],
                              f"{row['rule']} 支持「{row[row['key']]}」。原键 {rec['key']} → 新键 {rec['key_after']}。"))
    for row in math:
        rec = numeric(row,atol,rtol)
        result.append(rec)
        items.append(question(row["id"],row["question"],"收到的回答　"+row["output"],
                              ["通过","数值不符","单位不符","超出容差","待解析"],rec["status"],
                              row["reason"]+" 目标为 "+rec["key"]+"，允许误差 "+rec["tolerance"]+"。"))
    if [r["id"] for r in result] != [x+str(n) for x in "KN" for n in range(1,7)]:
        raise ValueError("请核对 K、N 两组题号")
    chunks = []
    for name, group in (("原序、逆序", result[:6]),("原文、换算", result[6:])):
        counts = [sum(x[k] for x in group) for k in ("strict","checked")]
        chunks.append(f"{name}　{counts[0]}/6、{counts[1]}/6")
    return items, dict(rows=result, options=quiz, numbers=math), "\n".join(chunks), {"reasoning-slices.csv":csv_text(result)}
