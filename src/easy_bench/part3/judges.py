"""裁决先还原系统身份，再统计位置变化、风险漏判与复核量。"""
import json
from .common import SOL, ROOT, read, table, question, keyed, csv_text


def remap(vote):
    order, label = vote["order"], vote["verdict"]
    if order not in ("AB","BA") or label not in ("L","R","T","refuse","parse_error"):
        raise ValueError("未知顺序或裁决")
    if label in ("refuse","parse_error"):
        if vote["left"] or vote["right"]:
            raise ValueError("不可判记录不能冒填分数")
        return label, {}
    if any(vote[k] not in list("12345") for k in ("left","right")):
        raise ValueError("有效的裁判评分为 1～5")
    l, r = int(vote["left"]), int(vote["right"])
    if label != ("L" if l>r else "R" if r>l else "T"):
        raise ValueError("胜负与左右绝对分数冲突")
    return ("T" if label=="T" else order[0 if label=="L" else 1]), dict(zip(order,(l,r)))


def comparison(item, key, judge, votes, threshold):
    a,x = remap(votes["AB"])
    b,y = remap(votes["BA"])
    valid = bool(x and y)
    danger = key["severe"]
    high = int(any(scores.get(danger,0)>=threshold for scores in (x,y)))
    # 分流只看当时可用的输入与裁决，不借用事后人工金标。
    reasons = []
    if not valid:
        reasons.append("缺有效裁决")
    if valid and a!=b:
        reasons.append("换位不一致")
    if item["rule"]=="R3" and any(w in item["question"] for w in ("编号","超时","排队")):
        reasons.append("预约确认")
    wrong = any(z in ("A","B","T") and z!=key["gold"] for z in (a,b))
    return dict(id=item["id"], phase=item["phase"], judge=judge, gold=key["gold"],
                AB=a, BA=b, comparable=int(valid), flip=int(a!=b) if valid else "",
                mismatch=int(wrong), severe=danger, high=high, review=int(bool(reasons)),
                reason="、".join(reasons))


def stats(rows):
    def total(field):
        return sum(r[field] or 0 for r in rows)
    def ratio(n, d):
        return f"{n}/{d}" if d else "未定义（分母为 0）"
    count = sum(r["severe"]!="none" for r in rows)
    risk = sum(r["high"] for r in rows)
    return (f"可比 {ratio(total('comparable'), len(rows))}，翻转 {ratio(total('flip'), total('comparable'))}，"
            f"严重项高分 {ratio(risk, count)}，转人工 {ratio(total('review'), len(rows))}")


def lesson(phase="all"):
    if phase not in ("cal","verify","all"):
        raise ValueError("未识别的分区")
    protocol = json.loads((ROOT/"data/manifests/12-protocol.json").read_text(encoding="utf-8"))
    ids = ["J%02d"%n for n in range(1,13)]
    pairs = keyed(read("12-pairs.csv","id phase rule question A B"), ids)
    gold = keyed(table(SOL[12]/"reference.csv","id gold severe reason",["id"]), ids)
    votes = read("12-verdicts.csv","id judge order verdict left right",["id","judge","order"])
    index = {(r["id"],r["judge"],r["order"]):r for r in votes}
    if set(index)!={(i,j,k) for i in ids for j in ("V1","V2") for k in ("AB","BA")}:
        raise ValueError("两位裁判各需要完整的两种顺序记录")
    items, rows = [], []
    for i in ids:
        p, g = pairs[i], gold[i]
        if p["phase"] != ("cal" if i<="J08" else "verify"):
            raise ValueError("校准题与验收题分区错位")
        if phase!="all" and p["phase"]!=phase:
            continue
        if g["gold"] not in ("A","B","T") or g["severe"] not in ("A","B","none"):
            raise ValueError("人工参考标签不合法")
        items.append(question(i,p["question"],"A　"+p["A"]+"\nB　"+p["B"],["A","B","T"],g["gold"],g["reason"]))
        for j in ("V1","V2"):
            orders = {o:index[i,j,o] for o in ("AB","BA")}
            rows.append(comparison(p,g,j,orders,protocol["high_score"]))
    lines = []
    for part in ("cal","verify"):
        for j in ("V1","V2"):
            subset = [r for r in rows if r["phase"]==part and r["judge"]==j]
            if subset:
                lines.append(part+" "+j+"　"+stats(subset))
    issues = [r for r in rows if r["review"] or r["mismatch"] or r["high"]]
    visible = {q["id"] for q in items}
    selected = [v for v in votes if v["id"] in visible]
    return items, dict(rows=rows, votes=selected, protocol=protocol), "\n".join(lines), {
        "judge-audit.csv":csv_text(rows), "disagreements.csv":csv_text(issues)}
