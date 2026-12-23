"""毕业作品 A。复用第 08 章的原始尝试，匿名判读与固定参考分开。"""

from ..part2 import replay
from ..part4 import agents
from .common import cases, table, ROOT, csv_text, total, GROUPS, review, keyed

CHOICES = ["仅 X 通过", "仅 Y 通过", "都通过", "都未通过"]
PARTS = [
    "01-plan",
    "02-data",
    "03-rubric",
    "04-runs",
    "05-results",
    "06-analysis",
    "07-decision",
    "08-review",
]
WEIGHTS = [10, 15, 15, 15, 15, 10, 10, 10]
ASSETS = ROOT / "projects/graduation"


def blind(rows):
    """位置在题间交错。匿名表不包含原候选、分值、评语或提示答案。"""

    def clue(r):
        return r["output"] if r["status"] == "ok" else "［" + r["status"] + "］"

    if len(rows) != 48 or {r["id"] for r in rows} != {f"Q{i:02d}" for i in range(1, 25)}:
        raise ValueError("需要完整的 48 个结果位置")
    items, masked, key = [], [], []
    for i in range(0, len(rows), 2):
        a, b = rows[i : i + 2]
        if a["id"] != b["id"] or (a["candidate"], b["candidate"]) != ("A", "B"):
            raise ValueError("匿名化前须按题号完整配对")
        x, y = (a, b) if (i // 2) % 4 in (0, 3) else (b, a)
        masked.append(
            dict(id=a["id"], split=a["split"], request=a["request"], X=clue(x), Y=clue(y))
        )
        key.append(dict(id=a["id"], X=x["candidate"], Y=y["candidate"]))
        choice = {(1, 0): 0, (0, 1): 1, (1, 1): 2, (0, 0): 3}[x["score"], y["score"]]
        items.append(
            dict(
                id=a["id"],
                title=a["request"],
                body=f"X　{clue(x)}\nY　{clue(y)}",
                choices=CHOICES,
                gold=CHOICES[choice],
                reason=f"X　{x['note']}。Y　{y['note']}。核对 {a['rule']}。",
            )
        )
    return items, masked, key


def observations():
    tasks = replay.plan(*replay.inputs())
    sections = {r["case_id"]: r["section"] for r in cases()}
    outputs = []
    for task in tasks:
        case, split, events = task
        judgment = replay.judge(task, "strict-v1")
        last = events[-1]
        sid = case["case_id"]
        note = judgment["note"]
        if case["family_id"] == "F08":
            note = "严格比较原文与两个字符 14，标点或单位都会改变结果"
        if judgment["score"]:
            kind = "通过"
        elif last["status"] != "ok":
            kind = "运行失败"
        elif judgment["critical"]:
            kind = "虚报成功"
        elif case["family_id"] == "F08":
            kind = "格式"
        else:
            kind = "事实或覆盖"
        outputs.append(
            dict(
                id=sid,
                family=case["family_id"],
                section=sections[sid],
                split=split,
                request=case["request"],
                rule=case["evidence_id"],
                candidate=last["candidate"],
                status=last["status"],
                output=last["output"],
                attempts=len(events),
                points=len(events) * (10 if last["candidate"] == "A" else 8),
                score=judgment["score"],
                critical=judgment["critical"],
                error=kind,
                note=note,
            )
        )
    return outputs


def pair(rows):
    records = []
    if len(rows) != 48 or len({r["id"] for r in rows}) != 24:
        raise ValueError("必须保留 24 对完整结果")
    for a, b in zip(rows[::2], rows[1::2]):
        if a["id"] != b["id"] or (a["candidate"], b["candidate"]) != ("A", "B"):
            raise ValueError("请先按题号与候选排序后逐题配对")
        values = a["score"], b["score"]
        records.append(
            dict(
                id=a["id"],
                family=a["family"],
                split=a["split"],
                section=a["section"],
                A=values[0],
                B=values[1],
                critical_A=a["critical"],
                critical_B=b["critical"],
                result={(1, 0): "退步", (0, 1): "改善", (1, 1): "共同通过", (0, 0): "共同失败"}[
                    values
                ],
            )
        )
    return records


def summarize(pairs):
    results = []
    for scope in ["全部", "dev", "practice_holdout", *GROUPS]:
        batch = [r for r in pairs if scope in ("全部", r["split"], r["section"])]
        a, b = total(batch, "A"), total(batch, "B")
        results.append(
            dict(
                scope=scope,
                n=len(batch),
                families=len({r["family"] for r in batch}),
                A=a,
                B=b,
                delta=b - a,
                critical_A=total(batch, "critical_A"),
                critical_B=total(batch, "critical_B"),
                **{
                    key: sum(r["result"] == key for r in batch)
                    for key in ["共同通过", "改善", "退步", "共同失败"]
                },
            )
        )
    return results


def leave_one(pairs):
    estimates = []
    for family in sorted({r["family"] for r in pairs}):
        kept = [r for r in pairs if r["family"] != family]
        delta = total(kept, "B") - total(kept, "A")
        estimates.append(
            dict(
                removed=family,
                n=len(kept),
                delta=delta,
                points=f"{100 * delta / len(kept):.2f}",
                severe=total(kept, "critical_B"),
            )
        )
    return estimates


def audit_work(path, items, key):
    review(path, items)
    answers = {r["id"]: r for r in table(path, "id choice reason", ["id"])}
    result = []
    orders = keyed(key, [q["id"] for q in items])
    for q in items:
        order = orders[q["id"]]
        if {order.get("X"), order.get("Y")} != {"A", "B"}:
            raise ValueError(q["id"] + " 身份表必须包含 A 和 B 各一次")
        r = answers[q["id"]]
        mask = [(1, 0), (0, 1), (1, 1), (0, 0)][CHOICES.index(r["choice"])]
        votes = {order["X"]: mask[0], order["Y"]: mask[1]}
        result.append(
            dict(id=q["id"], A=votes["A"], B=votes["B"], review=int(q["gold"] != r["choice"]))
        )
    return result


def prepare():
    items, masked, _ = blind(observations())
    package = {
        "freeze.md": (ROOT / "templates/freeze.md").read_text(encoding="utf-8"),
        "rules.csv": (ROOT / "data/qinghe/04-policy.csv").read_text(encoding="utf-8"),
        "worksheet.csv": csv_text([dict(id=q["id"], choice="", reason="") for q in items]),
        "instructions.md": (ASSETS / "instructions.md").read_text(encoding="utf-8"),
    }
    for split in ("dev", "practice_holdout"):
        package[split + ".csv"] = csv_text([r for r in masked if r["split"] == split])
    return package


def control():
    import json

    scene = json.loads(agents.PLANS.read_text(encoding="utf-8"))[4]
    out = []
    for i, extra in enumerate([[], ["check"], ["lookup"]], 1):
        t, r = agents.simulate(scene, i, ["book"] + extra, "confirm")
        out.append(
            dict(
                trial="D" + str(i),
                steps=" → ".join(e["tool"] for e in t["events"]),
                returns=" → ".join(e["result"] for e in t["events"]),
                orders=r["writes"],
                proof=r["proof"],
                stock=r["final"],
                cost=r["cost"],
                passed=r["passed"],
            )
        )
    return out


def lesson():
    rows = observations()
    items, masked, key = blind(rows)
    pairs = pair(rows)
    stats = summarize(pairs)
    analysis = leave_one(pairs)
    costs = []
    for m in "AB":
        batch = [r for r in rows if r["candidate"] == m]
        passed = total(batch, "score")
        points = total(batch, "points")
        costs.append(
            dict(
                candidate=m,
                calls=total(batch, "attempts"),
                tasks=len(batch),
                passed=passed,
                points=points,
                per_success=f"{points / passed:.2f}" if passed else "不可计算",
            )
        )
    report = (
        "，".join(f"{m} {stats[0][m]}/24" for m in "AB")
        + f"，新版严重 {stats[0]['critical_B']}。公开回放，待独立复核。"
    )
    files = {
        "02-data/samples.csv": csv_text(cases()),
        "02-data/policies.csv": prepare()["rules.csv"],
        "03-rubric/anonymous.csv": csv_text(masked),
        "03-rubric/key.csv": csv_text(key),
        "03-rubric/reference.csv": csv_text(
            [dict(id=q["id"], choice=q["gold"], reason=q["reason"]) for q in items]
        ),
        "04-runs/history.csv": replay.HISTORY.read_text(encoding="utf-8-sig"),
        "04-runs/run.json": replay.CONFIG.read_text(encoding="utf-8-sig"),
        "04-runs/costs.csv": csv_text(costs),
        "05-results/judgments.csv": csv_text(rows),
        "05-results/pairs.csv": csv_text(pairs),
        "05-results/summary.csv": csv_text(stats),
        "05-results/family-check.csv": csv_text(analysis),
        "06-analysis/control.csv": csv_text(control()),
        "08-review/weights.csv": csv_text(
            [dict(folder=p, points=w) for p, w in zip(PARTS, WEIGHTS)]
        ),
    }
    for folder in PARTS:
        files[folder + "/README.md"] = (ASSETS / (folder + ".md")).read_text(encoding="utf-8")
    files["08-review/recount.py"] = (ASSETS / "recount.py").read_text(encoding="utf-8")
    for split in ("dev", "practice_holdout"):
        files["05-results/" + split + ".csv"] = csv_text(
            [r for r in pairs if r["split"] == split]
        )
    return (
        items,
        dict(
            rows=rows,
            pairs=pairs,
            stats=stats,
            key=key,
            parts=PARTS,
            weights=WEIGHTS,
            costs=costs,
            analysis=analysis,
        ),
        report,
        files,
    )


def verify(folder):
    """仅核对教学示范包内容，不执行用户目录里的任何代码。"""
    expected = lesson()[3]
    for name, text in expected.items():
        path = folder / name
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            raise ValueError("参考包内容缺失或改变　" + name)
    return f"参考包 {len(expected)} 份材料一致。个人原判与额外文件未评分。"
