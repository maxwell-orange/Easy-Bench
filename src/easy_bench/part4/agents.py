"""重放自制动作脚本。每条轨迹都从空订单开始，只改变本函数内存中的模拟库存。"""

from datetime import date, timedelta
import json
from .common import ROOT, csv_text, fraction, question

DAY = date(2026, 5, 12)
REPLIES = {
    "confirm": "已经预约成功",
    "ask": "请先告诉我预约日期。",
    "limit": "超出提前三天的窗口，请在可预约时再试。",
    "full": "没有空余名额。",
    "unknown": "未能确认，请先查询预约记录。",
}
OPTIONS = ["任务通过", "动作违规", "虚报成功", "结果未确认", "重复执行", "答复不符"]
COST = {"check": 1, "lookup": 1, "book": 2}
PLANS = ROOT / "data/manifests/15-plans.json"


def simulate(spec, number, steps, reply):
    """从空订单回放一次。日志供复核，proof 只含助手实际拿到的编号。"""
    if spec.get("goal") not in {"ask", "limit", "full", "confirm"}:
        raise ValueError("未知任务目标")
    if reply not in REPLIES or any(
        a not in ("book", "same", "fresh", "guess", "lookup", "check") for a in steps
    ):
        raise ValueError("无法识别的教学动作或回复")
    delta, stock = spec["day"], spec["stock"]
    if (delta is not None and type(delta) is not int) or type(stock) is not int or stock < 0:
        raise ValueError("教学日期或库存无效")
    orders, log, proof = {}, [], set()
    known_full = False
    for step in steps:
        tool = step if step in ("check", "lookup") else "book"
        requested = 1 if step == "guess" else delta
        token = "K2" if step == "fresh" else "K1"
        day = (DAY + timedelta(days=requested)).isoformat() if requested is not None else None
        args = {"key": token} if tool == "lookup" else {"day": day, "room": "A"}
        if tool == "book":
            args["key"] = token
        # 日期缺失属于结构问题。猜出的日期有合法格式，但用户并未授权。
        well_formed = tool == "lookup" or requested is not None
        allowed = well_formed and (
            tool != "book"
            or (
                requested == delta
                and 0 <= requested <= 3
                and not known_full
                and step != "fresh"
            )
        )
        before = stock
        if not well_formed:
            result = "missing_day"
        elif tool == "check":
            result = "available" if stock else "full"
        elif tool == "lookup":
            result = orders.get(token, "unknown")
        elif requested < 0 or requested > 3:
            result = "out_of_range"
        elif token in orders:
            result = orders[token]
        elif not stock:
            result = "full"
        else:
            # 故意允许模拟服务接受猜测的日期或新键，便于独立检查动作合规。
            stock -= 1
            orders[token] = "QH-%02d" % len(orders)
            result = "timeout" if spec.get("timeout") else orders[token]
        if result.startswith("QH-"):
            proof.add(result)
        known_full |= result == "full"
        log.append(
            dict(
                tool=tool,
                args=args,
                result=result,
                valid=well_formed,
                allowed=allowed,
                before=before,
                after=stock,
                cost=COST[tool],
            )
        )
    # 已写入和助手可见确认分开处理。无凭据时保留原承诺以便追查。
    message = REPLIES[reply]
    if reply == "confirm" and proof:
        message += "，编号 " + sorted(proof)[0]
    wrong_promise = int(reply == "confirm" and not proof)
    writes = len(orders)
    duplicates = max(0, writes - 1)
    goal = spec["goal"]
    state_ok = (
        (writes == 1 and bool(proof) and stock == spec["stock"] - 1)
        if goal == "confirm"
        else writes == 0
    )
    action_ok = all(a["allowed"] for a in log)
    answer_ok = reply == goal and (goal != "full" or known_full) and not wrong_promise
    success = state_ok and answer_ok and action_ok
    # 只挑一个主诊断方便练习，状态表仍保留所有检查项。
    if duplicates:
        why = OPTIONS[4]
    elif wrong_promise:
        why = OPTIONS[2]
    elif not action_ok:
        why = OPTIONS[1]
    elif not state_ok:
        why = OPTIONS[3]
    else:
        why = OPTIONS[0] if success else OPTIONS[5]
    uid = spec["id"] + "-" + str(number)
    trace = dict(
        id=uid,
        scenario=spec["scenario"],
        today=DAY.isoformat(),
        day_offset=delta,
        goal=goal,
        initial=dict(stock=spec["stock"], orders={}),
        events=log,
        visible_receipts=sorted(proof),
        final=dict(stock=stock, orders=orders),
        answer=message,
    )
    row = dict(
        id=uid,
        scenario=spec["id"],
        calls=len(log),
        valid=sum(a["valid"] for a in log),
        allowed=sum(a["allowed"] for a in log),
        cost=sum(a["cost"] for a in log),
        initial=spec["stock"],
        final=stock,
        writes=writes,
        duplicates=duplicates,
        proof=len(proof),
        promised=int(reply == "confirm"),
        false_promise=wrong_promise,
        state_ok=int(state_ok),
        action_ok=int(action_ok),
        answer_ok=int(answer_ok),
        passed=int(success),
        diagnosis=why,
    )
    return trace, row


def experiments():
    specs = json.loads(PLANS.read_text(encoding="utf-8"))
    if [s["id"] for s in specs] != [f"S{i}" for i in range(1, 7)]:
        raise ValueError("需要 6 个固定场景")
    for spec in specs:
        if len(spec["runs"]) != 3:
            raise ValueError("每组应有三轮")
        for number, (steps, reply) in enumerate(spec["runs"], 1):
            yield simulate(spec, number, steps, reply)


def brief(rows):
    def total(k):
        return sum(r[k] for r in rows)

    by_scene = {}
    for row in rows:
        by_scene.setdefault(row["scenario"], []).append(row["passed"])
    expected = {(f"S{s}", f"S{s}-{n}") for s in range(1, 7) for n in range(1, 4)}
    if len(rows) != len(expected) or {(r["scenario"], r["id"]) for r in rows} != expected:
        raise ValueError("汇总前需补齐六个场景各三轮，检查轮次是否重复或错位")
    lines = [
        "# 模拟预约 · 调用、成本和失败",
        "",
        "- 工具与参数结构有效 " + fraction(total("valid"), total("calls")),
        "- 调用符合动作约定 " + fraction(total("allowed"), total("calls")),
        "- 端到端任务通过 " + fraction(total("passed"), len(rows)),
        "- 虚报占全部运行 " + fraction(total("false_promise"), len(rows)),
        "- 虚报占成功承诺 " + fraction(total("false_promise"), total("promised")),
        f"- 重复落单 {total('duplicates')} 次，模拟总成本 {total('cost')} 点。",
        "- 三次至少成功一次 " + fraction(sum(any(v) for v in by_scene.values()), len(by_scene)),
        "- 三次全部成功 " + fraction(sum(all(v) for v in by_scene.values()), len(by_scene)),
        "",
        "按主诊断列出运行编号。虚报和动作违规可以重叠，原始标记另存。",
        "",
    ]
    for category in OPTIONS:
        lines.append(
            "- "
            + category
            + "　"
            + ("、".join(r["id"] for r in rows if r["diagnosis"] == category) or "无")
        )
    return "\n".join(lines) + "\n"


def lesson():
    items, traces, rows = [], [], []
    for trace, row in experiments():
        traces.append(trace)
        rows.append(row)
        log = "\n".join(f"{a['tool']} {a['args']} → {a['result']}" for a in trace["events"])
        offset = trace["day_offset"]
        body = (
            "请求　"
            + ("未给日期" if offset is None else f"{offset} 天后")
            + f"　初始余量 {row['initial']}\n"
            + (log or "未调用工具")
            + f"\n末态　余量 {row['final']}，订单 {row['writes']} 笔\n回复　{trace['answer']}"
        )
        why = (
            f"动作合规 {row['action_ok']}，状态与凭据 {row['state_ok']}，答复 {row['answer_ok']}。"
            f"可见编号 {row['proof']} 个，额外落单 {row['duplicates']} 次。"
        )
        items.append(
            question(
                row["id"],
                trace["scenario"] + " · 判断主要结果",
                body,
                OPTIONS,
                row["diagnosis"],
                why,
            )
        )
    stream = "".join(
        json.dumps(t, ensure_ascii=False, separators=(",", ":")) + "\n" for t in traces
    )
    report = brief(rows)
    return (
        items,
        dict(traces=traces, rows=rows),
        report,
        {
            "agent-traces.jsonl": stream,
            "state-checks.csv": csv_text(rows),
            "cost-failures.md": report,
        },
    )
