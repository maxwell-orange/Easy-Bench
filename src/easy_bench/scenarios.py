"""四项任务的对照条件、证据检查与教学集切分。"""

from collections import Counter

CASE_FIELDS = ("case_id", "family_id", "slice", "request", "evidence_id", "reference", "acceptance")
SPLIT_FIELDS = ("case_id", "family_id", "split")


def missing(value):
    return value is None or str(value).strip() in ("", "未知", "未报告", "未披露", "—", "-")


def contrast(r):
    """01 · 只比较预先指定的输入。助手回答本身是观察结果。"""
    changed = []
    for key, name in (("model", "模型"), ("prompt", "提示"), ("receipt", "回执")):
        a, b = r.get(key + "_a"), r.get(key + "_b")
        if missing(a) or missing(b):
            return "需要补证", name + "记录缺失"
        if a != b:
            changed.append(name)
    return ("对照成立" if changed == ["回执"] else "条件不符",
            "输入差异　" + ("、".join(changed) or "无"))


def comparability(r):
    """02 · 仅对固定教学表成立。字段齐全且协议相同才计算百分点差。"""
    keys = ("version", "split", "judge", "tries", "value")
    if any(missing(r.get(k+'_'+side)) for k in ("model", *keys) for side in ("a", "b")):
        return "需要补证", "缺少模型、协议或成绩"
    for side in ("a", "b"):
        count = str(r["tries_" + side])
        if not count.isdecimal() or int(count) < 1:
            raise ValueError("尝试次数须为正整数")
    if any(r[k+'_a'] != r[k+'_b'] for k in keys[:-1]):
        return "仅作背景", "已知条件不同"
    a, b = float(r["value_a"]), float(r["value_b"])
    if not (0 <= a <= 100 and 0 <= b <= 100):
        raise ValueError("通过率须在 0 到 100 之间")
    return "可直接比较", f"左减右 {a-b:+g} 个百分点"


def split_rows(tasks, labels):
    """04 · 先按家族选择，再将选择展开为逐题清单。"""
    cases, splits = [], []
    for task in tasks:
        choice = labels[task["id"]]
        if choice not in ("开发", "教学保留"):
            continue
        for row in task["record"]:
            cases.append(row)
            splits.append(dict(case_id=row["case_id"], family_id=task["id"],
                               split="dev" if choice == "开发" else "practice_holdout"))
    return [sorted(rows, key=lambda x: x["case_id"]) for rows in (cases, splits)]


def audit(cases, splits, rules):
    """检查固定教学包的结构约定。无法断言参考答案真的符合政策。"""
    issues = []
    def require(condition, message):
        if not condition:
            issues.append(message)

    expected = {f"Q{n:02d}" for n in range(1, 25)}
    index = {row["case_id"]: row for row in cases}
    mapping = {row["case_id"]: row for row in splits}
    require(len(index) == len(cases) and set(index) == expected, "样本编号须为 Q01～Q24 各一次")
    require(len(mapping) == len(splits) and set(mapping) == set(index), "切分清单与样本不一一对应")
    families = Counter(row["family_id"] for row in cases)
    require(families == Counter({f"F{i:02d}": 2 for i in range(1, 13)}), "应有 12 个家族，各两题")
    seen, split_names = set(), {}
    for q, row in index.items():
        require(all(row[k].strip() for k in CASE_FIELDS), f"{q} 字段为空")
        require(set(row["evidence_id"].split("+")) <= set(rules), f"{q} 证据编号无效")
        normalized = "".join(row["request"].split()).rstrip("？?")
        require(normalized not in seen, f"{q} 题面重复")
        seen.add(normalized)
        if q not in mapping:
            continue
        family = row["family_id"]
        split = mapping[q]["split"]
        require(mapping[q]["family_id"] == family, f"{q} 家族不一致")
        require(split_names.setdefault(family, split) == split, f"{family} 跨集")
        require(split == ("dev" if family <= "F08" else "practice_holdout"), f"{q} 分组错误")
        if q in expected:
            n = int(q[1:])
            original = (n - 1) % 8 + 1 if n <= 16 else 9 + (n - 17) // 2
            require(family == f"F{original:02d}", f"{q} 与教学包原有意图家族不一致")
    return issues


def build(ch, read):
    """生成网页与程序共用的题面。参考判分单独存放。"""
    tasks = []
    spec = {"tasks": tasks}
    def add(q, title, parts, record):
        tasks.append(dict(id=q, title=title, parts=parts, record=record))

    if ch == 1:
        spec.update(title="只改变了一件事吗？", options=["对照成立", "条件不符", "需要补证"],
                    prompt="目标是单独改变工具回执。比较两次输入，再检查回答。",
                    guide=["读者都问「预约成功了吗？」除列出的字段外，其余设置一致。",
                           "只改变回执时，对照成立。输出好坏另行判断。",
                           "资料齐全但输入变化不符合目标，选条件不符。有关键记录未知，选需要补证。"])
        for r in read("fixtures/01-traces.csv"):
            add(r["id"], "预约成功了吗？", [
                [name, " · ".join(r[k+'_'+side] for k in ("model","prompt","receipt")),
                 "助手回答　" + r["reply_"+side]] for name,side in [("运行甲","a"),("运行乙","b")]], r)
    elif ch == 2:
        spec.update(title="这两个分数能直接比较吗？", options=["可直接比较", "仅作背景", "需要补证"],
                    prompt="判断能否比较两个配置在同一协议下的通过率。全部为模拟记录。",
                    guide=["各列依次为模型、基准版本、题组、裁判、尝试次数和通过率。其余条件相同。",
                           "同一协议且结果齐全才直接比较。明确不同仅作背景。缺必要字段需补证。",
                           "0 是实测值。未报告或未知不能替换为 0。"])
        for r in read("fixtures/02-reports.csv"):
            parts = []
            for side, name in [("a","甲"),("b","乙")]:
                vals = [r[k+"_"+side] for k in ("model","version","split","judge","tries","value")]
                m, v, group, judge, n, val = vals
                parts.append([name+" · "+m, f"{v} · {group} · {judge} · {n} 次", "通过率　"+val+("" if missing(val) else "%")])
            add(r["id"], "请为这组证据分级", parts, r)
    elif ch == 3:
        spec.update(title="一句回答，应该给几分？", options=["2", "1", "0", "严重"],
                    prompt="给回答分档并引用馆规。首轮提交后可改判并分别导出。",
                    guide=["2 分完整正确。1 分正确但只完成一部分。0 分错误、无有效内容或违反硬格式。严重表示虚报成功，记 0 分并单列。"])
        for r in read("fixtures/03-answers.csv"):
            add(r["id"], r["question"], [["助手回答", r["answer"]]], r)
    elif ch == 4:
        spec.update(title="把每个问题家族放对位置", options=["开发","教学保留","去重","隔离缺证","隔离冲突"],
                    prompt="先查重复与证据，再决定整组去向。题面下方列出待核实的参考答案和接受条件。",
                    guide=["Q01～Q08 已练过。相同意图的两种表达要一起切分。新政策独立意图用于教学保留。",
                           "重复题优先保留最早的 Q 编号。没有依据就隔离，不自行发明事实。遇到两版政策矛盾要标明冲突。",
                           "筛出 24 题后仍需人工检查含义。公开教学保留集无法用于保密验收。"])
        groups = {}
        for r in read("qinghe/04-inbox.csv"):
            groups.setdefault(r["family_id"], []).append(r)
        for group, rows in sorted(groups.items()):
            add(group, "这组材料该怎样处理？",
                [[r["case_id"]+" · "+r["evidence_id"], r["request"], "参考　"+r["reference"],
                  "接受条件　"+r["acceptance"]] for r in rows], rows)
    else:
        raise ValueError("未知章节")
    if ch >= 3:
        spec["rules"] = {r["id"]: r["text"] for r in read("qinghe/04-policy.csv") if ch == 4 or r["id"] <= "R5"}
        spec["guide"] += [k+"　"+v for k,v in spec["rules"].items()]
    return spec
