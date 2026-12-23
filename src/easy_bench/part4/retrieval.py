"""受控检索与固定回答回放。改变 k 只复算检索，不为新上下文编造回答。"""

from datetime import date
from .common import ROOT, read, table, keyed, question, fraction, csv_text

AS_OF = "2026-05-12"
MODES = ("none", "retrieved", "oracle")
CHOICES = ["证据齐全", "未找全", "有据未用", "过期条款", "引用错位", "合理拒答", "无据作答"]


def documents():
    return table(
        ROOT / "data/qinghe/13-documents.csv", "id start end title keywords text", ["id"]
    )


def valid(doc, when=AS_OF):
    d = date.fromisoformat(when)
    return date.fromisoformat(doc["start"]) <= d and (
        not doc["end"] or d <= date.fromisoformat(doc["end"])
    )


def rank(docs, query, active=False):
    """按相交词数降序和编号升序排列。重复输入同一关键词不会加权。"""
    terms = set(query.split())
    hits = []
    for doc in docs:
        overlap = terms.intersection(doc["keywords"].split())
        if overlap and (not active or valid(doc)):
            hits.append((-len(overlap), doc["id"]))
    return [doc for _, doc in sorted(hits)]


def metrics(order, gold, k):
    """每题单算，金标准为空的题不参与检索均值。"""
    if type(k) is not int or not 1 <= k <= 8 or len(order) != len(set(order)):
        raise ValueError("k 应为 1～8，文档不能重复")
    expected = set(gold)
    if not expected:
        return dict(hit="", recall="", rr="")
    positions = [i for i, d in enumerate(order[:k], 1) if d in expected]
    return dict(
        hit=int(bool(positions)),
        recall=len(positions) / len(expected),
        rr=1 / positions[0] if positions else 0.0,
    )


def position(slot, size=9):
    """把同一条款插入固定的干扰段。玩具阅读器仅检查首尾各两段。"""
    if (
        type(size) is not int
        or type(slot) is not int
        or not 5 <= size <= 101
        or not 1 <= slot <= size
    ):
        raise ValueError("段数限 5～101，位置必须在正文内")
    text = next(d["text"] for d in documents() if d["id"] == "D3")
    parts = [f"馆藏记录 {i:03d}，此段只介绍索引整理。" for i in range(1, size)]
    parts.insert(slot - 1, text)
    visible = parts[:2] + parts[-2:]
    return parts, any("确认编号" in p for p in visible)


def diagnose(q, docs, selected, claims, ok, refused):
    if not q["gold"]:
        return CHOICES[5 if refused else 6]
    if any(c["cite"] and not valid(docs[c["cite"]]) for c in claims):
        return CHOICES[3]
    if not set(q["gold"].split()) <= set(selected):
        return CHOICES[1]
    if not ok:
        return CHOICES[2]
    if any(c["valid_cite"] != 1 for c in claims):
        return CHOICES[4]
    return CHOICES[0]


def run_case(q, mode, docs, facts, top):
    """先按实际送入的材料核每个断言，再按全部必要事实判整题。"""
    context = {"none": [], "retrieved": top, "oracle": q["gold"].split()}[mode]
    refusal = q[mode] == "?"
    atoms, answer = [], []
    for raw in [] if refusal else q[mode].split():
        code, _, cite = raw.partition(":")
        if code not in facts or (cite and cite not in context):
            raise ValueError(q["id"] + " 未提供的事实编码或引用")
        f = facts[code]
        available = f["doc"] in context and valid(docs[f["doc"]])
        binding = f["truth"] if available else "缺证"
        answer.append(f["text"] + (" [" + cite + "]" if cite else ""))
        atoms.append(
            dict(
                id=q["id"],
                mode=mode,
                atom=code,
                text=f["text"],
                check_doc=f["doc"],
                truth=f["truth"],
                context=binding,
                cite=cite,
                valid_cite=int(cite == f["doc"] and binding == "支持") if cite else "",
            )
        )
    required = q["need"].split()
    ok = (sorted(a["atom"] for a in atoms) == sorted(required)) if required else refusal
    label = diagnose(q, docs, context, atoms, ok, refusal)
    trace = dict(
        id=q["id"],
        mode=mode,
        context=" ".join(context),
        answer="现有资料无法确定，请向服务台核实。" if refusal else "。".join(answer),
        correct=int(ok),
        refusal=int(refusal),
        diagnostic=label,
    )
    return trace, atoms


def lesson(k=3, active=False):
    docs = documents()
    index = keyed(docs, ["D" + str(i) for i in range(1, 9)])
    facts = {r["id"]: r for r in read("13-claims.csv", "id text doc truth")}
    queries = read("13-questions.csv", "id question query gold need none retrieved oracle")
    items, trace, claims, ranks = [], [], [], []
    for q in queries:
        gold = q["gold"].split()
        # 固定回答是按原始前 3 篇写的。新排名只参与检索本身的统计。
        baseline = rank(docs, q["query"])[:3]
        order = rank(docs, q["query"], active)
        ranks.append(
            dict(
                id=q["id"],
                k=k,
                active=int(active),
                gold=q["gold"],
                top=" ".join(order[:k]),
                **metrics(order, gold, k),
            )
        )
        for mode in MODES:
            event, obs = run_case(q, mode, index, facts, baseline)
            trace.append(event)
            claims.extend(obs)
            if mode == "retrieved":
                passages = "\n".join(
                    f"{d}（{index[d]['start']} 至 {index[d]['end'] or '现行'}）{index[d]['text']}"
                    for d in baseline
                )
                body = "取回文档\n" + (passages or "无匹配") + "\n\n回答　" + event["answer"]
                reason = (
                    "应查 "
                    + (q["gold"] or "无可回答的数值依据")
                    + "。"
                    + (
                        "。".join(facts[t]["text"] for t in q["need"].split())
                        or "资料不足，需引导核实。"
                    )
                )
                items.append(
                    question(q["id"], q["question"], body, CHOICES, event["diagnostic"], reason)
                )
    eligible = [r for r in ranks if r["gold"]]
    brief = [f"检索 k={k}，可回答 {len(eligible)} 题"]
    for field in ("hit", "recall", "rr"):
        brief.append(f"{field}　{sum(r[field] for r in eligible) / len(eligible):.2%}")
    for mode in MODES:
        subset = [t for t in trace if t["mode"] == mode]
        brief.append(
            mode
            + " 固定输入任务成功 "
            + fraction(sum(t["correct"] for t in subset), len(subset))
        )
    used = [r for r in claims if r["mode"] == "retrieved"]
    cited = [r for r in used if r["cite"]]
    brief += [
        "原始 top3 的引用正确 " + fraction(sum(r["valid_cite"] for r in cited), len(cited)),
        "可见证据支持 " + fraction(sum(r["context"] == "支持" for r in used), len(used)),
    ]
    return (
        items,
        dict(docs=docs, queries=queries, trace=trace, claims=claims, ranks=ranks),
        "\n".join(brief),
        {
            "retrieval-trace.csv": csv_text(trace),
            "claim-evidence.csv": csv_text(claims),
            "rankings.csv": csv_text(ranks),
        },
    )
