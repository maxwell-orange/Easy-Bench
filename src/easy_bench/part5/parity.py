"""20 题两条管线。先按计划对齐，再统计逐次消耗和逐题结论。"""

from .common import cases, DATA, csv_text, table, p95, total, question, json_text

FIELDS = (
    "id attempt status raw parsed reported input_units output_units wait_ms first_ms elapsed_ms"
)
OPTIONS = ["一致", "响应变化", "解析变化", "记分变化", "共同失败"]
RATES = {"A": (2, 6), "B": (1, 4)}
CONFIG = dict(
    version="short-20-v1",
    prompt="只输出规范短答。\n{request}",
    stop=["\n"],
    concurrency=1,
    cache=False,
    max_attempts=2,
    retry_on=["rate_limit", "timeout"],
    retry_required=False,
    final_attempt="按尝试号取末次，失败计零，所有尝试计费计时",
    precision="固定文本，无推理精度",
    aggregation="按计划任务等权",
    protocol="A 严格，B 去掉一个尾部句号，另含一次记分故障",
    rates_per_1000=RATES,
)


def attempts(mode):
    return table(DATA / f"18-{mode}.csv", FIELDS, ["id", "attempt"])


def group(log, ids):
    tasks = {k: [] for k in ids}
    if not tasks or len(tasks) != len(ids):
        raise ValueError("检查计划编号是否为空或重复")
    for r in log:
        if r["id"] not in tasks or r["status"] not in ("ok", "timeout", "rate_limit"):
            raise ValueError("计划外编号或未知状态")
        good = r["status"] == "ok"
        if good != bool(r["raw"]) or good != bool(r["parsed"]) or good != bool(r["first_ms"]):
            raise ValueError("响应、首字与状态冲突")
        if r["reported"] not in ("0", "1") or (not good and int(r["reported"])):
            raise ValueError("记分异常")
        if (
            min(int(r[k]) for k in ("input_units", "output_units", "wait_ms", "elapsed_ms")) < 0
            or int(r["elapsed_ms"]) == 0
        ):
            raise ValueError("用量或耗时异常")
        if good and not 0 <= int(r["first_ms"]) <= int(r["elapsed_ms"]):
            raise ValueError("首字超出请求时间")
        tasks[r["id"]].append(r)
    for key, events in tasks.items():
        events.sort(key=lambda r: int(r["attempt"]))
        if [e["attempt"] for e in events] not in (["1"], ["1", "2"]) or any(
            e["status"] not in CONFIG["retry_on"] for e in events[:-1]
        ):
            raise ValueError(key + " 缺题、重复或非法重试")
    return tasks


def strict(event, target):
    return int(event["status"] == "ok" and event["raw"] == target)


def billing(mode, events, rates):
    ins, outs = total(events, "input_units"), total(events, "output_units")
    a, b = rates
    if any(type(v) is not int or not 0 <= v <= 100 for v in rates):
        raise ValueError("教学费率须为 0～100 的整数")
    # 请求串行，排队和重试等待全部发生在首次回答之前。
    duration = total(events, "elapsed_ms") + total(events, "wait_ms")
    last = events[-1]
    first = (
        duration - int(last["elapsed_ms"]) + int(last["first_ms"]) if last["first_ms"] else ""
    )
    return dict(
        mode=mode,
        id=last["id"],
        attempts=len(events),
        status=last["status"],
        input_units=ins,
        output_units=outs,
        input_rate_per_1000=a,
        output_rate_per_1000=b,
        millipoints=ins * a + outs * b,
        first_ms=first,
        ms=duration,
    )


def rollup(costs):
    passed = total(costs, "correct")
    ms = total(costs, "ms")
    paid = total(costs, "millipoints")
    first = [r["first_ms"] for r in costs if r["first_ms"] != ""]
    return dict(
        mode=costs[0]["mode"],
        tasks=len(costs),
        calls=total(costs, "attempts"),
        passed=passed,
        points=f"{paid / 1000:.3f}",
        per_success=f"{paid / (1000 * passed):.4f}" if passed else "不可计算",
        p95_ms=p95([r["ms"] for r in costs]),
        first_n=len(first),
        mean_first_ms=f"{sum(first) / len(first):.2f}" if first else "不可计算",
        total_ms=ms,
        tasks_s=f"{1000 * len(costs) / ms:.3f}",
    )


def lesson():
    rows = cases()[:20]
    grouped = {m: group(attempts(m), [r["case_id"] for r in rows]) for m in "AB"}
    pairs, items, costs = [], [], []
    for case in rows:
        key, ref = case["case_id"], case["reference"]
        a, b = [grouped[m][key][-1] for m in "AB"]
        if (a["status"], a["raw"]) != (b["status"], b["raw"]):
            label, reason = OPTIONS[1], "原文或状态已不同。先查输入与生成过程。"
        elif a["status"] != "ok":
            label, reason = OPTIONS[4], "两边没有可交付回答，仍进入任务分母和成本。"
        elif a["parsed"] != b["parsed"]:
            label, reason = OPTIONS[2], "相同原文得到不同解析结果。严格模式保留标点。"
        elif a["reported"] != b["reported"]:
            label, reason = OPTIONS[3], "同一解析串却记分不同，需要核对标签和日志。"
        else:
            label, reason = OPTIONS[0], "状态、原文、解析和记分一致。"
        pair = dict(id=key, diagnosis=label, target=ref)
        display = []
        for mode, event in zip("AB", (a, b)):
            score = strict(event, ref)
            pair.update(
                {mode + "_" + field: event[field] for field in ("raw", "parsed", "reported")}
            )
            pair[mode + "_strict"] = score
            costs.append(dict(billing(mode, grouped[mode][key], RATES[mode]), correct=score))
            display.append(
                mode
                + "　"
                + event["status"]
                + "　原文「"
                + event["raw"]
                + "」　解析「"
                + event["parsed"]
                + "」　记 "
                + event["reported"]
            )
        pairs.append(pair)
        items.append(
            question(
                key,
                case["request"],
                "规范目标　" + ref + "\n" + "\n".join(display),
                OPTIONS,
                label,
                reason,
            )
        )
    summary = [rollup([r for r in costs if r["mode"] == m]) for m in "AB"]
    brief = "\n".join(
        f"{s['mode']}　原记 {total(pairs, s['mode'] + '_reported')}/20，严格 {s['passed']}/20，{s['points']} 点，每成功 {s['per_success']} 点，P95 {s['p95_ms']} ms"
        for s in summary
    )
    report = (
        "# 20 题对齐报告\n\n两组固定日志，教学费率，串行无缓存。按题号配对，按尝试号取最终状态。\n\n"
        + brief.replace("\n", "\n\n")
        + "\n\n"
    )
    report += "\n".join(
        "- " + q["id"] + "　" + q["gold"] + "。" + q["reason"]
        for q in items
        if q["gold"] != OPTIONS[0]
    )
    report += "\n\n统一严格判分纠正了 B 的两处误记，未消除原文差异。20 题的 P95 只取第 19 个位置。失败计成本，首字等待只统计有输出的任务。仅支持固定输出复算。\n"
    return (
        items,
        dict(pairs=pairs, costs=costs, summary=summary, rates=RATES),
        brief,
        {
            "parity.csv": csv_text(pairs),
            "cost-sheet.csv": csv_text(costs),
            "performance.csv": csv_text(summary),
            "parity-report.md": report,
            "protocol.json": json_text(CONFIG),
        },
    )
