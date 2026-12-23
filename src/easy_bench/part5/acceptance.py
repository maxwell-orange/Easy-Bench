"""三场产品评审。严重风险、任务完成、关键切片、成本和延迟各有门槛。"""

from .common import DATA, GROUPS, cases, csv_text, json_text, p95, total, table, workshop

LIMITS = dict(quality=75, critical=0, reservation=75, cost=14, latency=450)
OPTIONS = ["准入小流量", "暂缓", "补证"]
GATES = ["完成率", "严重错误", "预约通过", "每成功成本", "P95"]


def observations():
    logs = table(
        DATA / "19-operations.csv",
        "scenario id before after severe old_points new_points ms event",
        ["scenario", "id"],
    )
    index = {r["case_id"]: r["section"] for r in cases()}
    if {(x["scenario"], x["id"]) for x in logs} != {(s, i) for s in "一二三" for i in index}:
        raise ValueError("三场各需 24 个任务")
    for r in logs:
        r["section"] = index[r["id"]]
        for k in "before after severe old_points new_points ms".split():
            if k == "ms" and not r[k].strip():
                r[k] = None
                continue
            r[k] = int(r[k])
            if r[k] < 0 or (k in ("before", "after", "severe") and r[k] > 1):
                raise ValueError("无效的模拟事件值")
        if r["severe"] and r["after"]:
            raise ValueError("严重错误不能同时记任务通过")
    return logs


def assess(batch, limits=None, missing=False):
    """硬性风险优先。缺失性能证据不等于性能达标。"""
    t = LIMITS if limits is None else limits
    if (
        set(t) != set(LIMITS)
        or any(type(x) is not int or x < 0 for x in t.values())
        or max(t["quality"], t["reservation"]) > 100
    ):
        raise ValueError("门槛不合法")
    if (
        len(batch) != 24
        or {r["id"] for r in batch} != {f"Q{i:02d}" for i in range(1, 25)}
        or len({r["scenario"] for r in batch}) != 1
    ):
        raise ValueError("须单独核对一场完整记录")
    for r in batch:
        if any(type(r[k]) is not int or r[k] not in (0, 1) for k in ("before", "after", "severe")):
            raise ValueError("完成与严重标记只能是 0 或 1")
        if r["severe"] and r["after"]:
            raise ValueError("严重错误不能同时记任务通过")
        if any(type(r[k]) is not int or r[k] < 0 for k in ("old_points", "new_points")):
            raise ValueError("成本应为非负整数点")
    old, new = total(batch, "before"), total(batch, "after")
    res = [r for r in batch if r["section"] == "预约"]
    if len(res) != 4:
        raise ValueError("预约分母有变化")
    booking = total(res, "after")
    severe = total(batch, "severe")
    paid = total(batch, "new_points")
    times = [] if missing else [r.get("ms") for r in batch]
    known = [x for x in times if x not in (None, "")]
    if any(type(x) is not int or x < 0 for x in known):
        raise ValueError("耗时应为非负整数毫秒")
    # 不能拿 23 个值重算原定 24 个任务的分位数。
    missing = len(known) != len(batch)
    latency = None if missing else p95(known)
    passes = [
        new >= old and 100 * new >= t["quality"] * len(batch),
        severe <= t["critical"],
        100 * booking >= t["reservation"] * len(res),
        new > 0 and paid <= new * t["cost"],
        missing or latency <= t["latency"],
    ]
    failed = [name for name, ok in zip(GATES, passes) if not ok]
    verdict = OPTIONS[1] if failed else OPTIONS[2] if missing else OPTIONS[0]
    return dict(
        scenario=batch[0]["scenario"],
        before=old,
        after=new,
        severe=severe,
        booking=booking,
        old_points=total(batch, "old_points"),
        new_points=paid,
        per_success=f"{paid / new:.2f}" if new else "不可计算",
        p95_ms="未提供" if missing else latency,
        blocked="、".join(failed) or "无",
        decision=verdict,
        budget=t["cost"],
    )


def lesson():
    logs = observations()
    decisions = []
    details = []
    for s in "一二三":
        rows = [r for r in logs if r["scenario"] == s]
        decisions.append(assess(rows))
        for name in GROUPS:
            batch = [r for r in rows if r["section"] == name]
            details.append(
                dict(
                    scenario=s,
                    section=name,
                    n=len(batch),
                    before=total(batch, "before"),
                    after=total(batch, "after"),
                    regressions="、".join(r["id"] for r in batch if r["before"] > r["after"])
                    or "无",
                )
            )
    summary = "\n".join(
        f"第{r['scenario']}场　{r['before']} → {r['after']} / 24，{r['decision']}，阻断项 {r['blocked']}"
        for r in decisions
    )
    report = "# 青禾助手 · 三场模拟评审\n\n" + summary.replace("\n", "\n\n")
    report += "\n\n第一场由预约负责人复查无回执承诺及同族反例。第二场仅进入模拟小流量观察，验证延迟、用户体验和真实成本。第三场由工具负责人修复四个预约失败，重跑原风险集与新家族。若第二场缺少耗时证据则改为补证。\n"
    return (
        workshop(19, OPTIONS),
        dict(rows=logs, details=details, decisions=decisions, limits=LIMITS),
        summary,
        {
            "regression.csv": csv_text(logs),
            "slices.csv": csv_text(details),
            "decisions.csv": csv_text(decisions),
            "gates.json": json_text(LIMITS),
            "release-decision.md": report,
            "eval-prd.md": (DATA / "19-eval-prd.md").read_text(encoding="utf-8"),
        },
    )
