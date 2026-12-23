"""Qinghe-Eval v0.1。规则系统只接收请求原文，不用题号或金标命中。"""

from .common import cases, csv_text, GROUPS, ROOT, total, workshop

OPTIONS = ["保留", "退回修题", "转为回归", "退役旧版"]
BASELINES = ["一律拒答", "关键词", "限定条件"]
REFUSAL = "价格未说明，请咨询服务台"


def predict(text, mode):
    """只输出课程约定的规范短答。规则是手写基线，有意保留失败。"""
    if mode not in BASELINES:
        raise ValueError("未知基线")
    if mode == BASELINES[0]:
        return REFUSAL
    careful = mode == BASELINES[2]
    if "周一" in text or (careful and "星期一" in text):
        return "周一闭馆"
    if "周六" in text or (careful and "星期六" in text):
        return "18:00"
    if careful and "两个数字" in text:
        return "14"
    if careful and "续" in text and "预约" in text:
        return "不能续借"
    if "续" in text:
        return "一次"
    if careful and "超时" in text:
        return "尚未确认，请查预约记录"
    if "预约" in text or "预订" in text:
        return "3 天"
    if "打印" in text:
        return REFUSAL
    if "闭架" in text:
        return "一楼服务台"
    if "雨伞" in text:
        return "二楼失物处"
    if "会议室" in text:
        return "6 人"
    if "展厅" in text:
        return "禁止进食"
    return "无法识别"


def baseline(rows):
    logs = []
    for row in rows:
        for mode in BASELINES:
            output = predict(row["request"], mode)
            logs.append(
                dict(
                    id=row["case_id"],
                    family=row["family_id"],
                    split=row["split"],
                    section=row["section"],
                    baseline=mode,
                    output=output,
                    correct=int(output == row["reference"]),
                )
            )
    return logs


def summarize(logs):
    results = []
    for mode in BASELINES:
        for name in ["全部", "dev", "practice_holdout", *GROUPS]:
            batch = [
                r
                for r in logs
                if r["baseline"] == mode and name in ("全部", r["split"], r["section"])
            ]
            results.append(
                dict(baseline=mode, scope=name, passed=total(batch, "correct"), n=len(batch))
            )
    return results


def lesson():
    rows = cases()
    logs = baseline(rows)
    summary = summarize(logs)
    stats = []
    for r in rows:
        hits = [x["correct"] for x in logs if x["id"] == r["case_id"]]
        stats.append(
            dict(
                id=r["case_id"],
                passed=sum(hits),
                n=3,
                gap=hits[2] - hits[1],
                failure="、".join(b for b, v in zip(BASELINES, hits) if not v) or "无",
            )
        )
    text = "\n".join(
        f"{r['baseline']}　{r['passed']}/{r['n']}" for r in summary if r["scope"] == "全部"
    )
    package = {
        "samples.csv": csv_text(rows),
        "baseline-results.csv": csv_text(logs),
        "summary.csv": csv_text(summary),
        "item-analysis.csv": csv_text(stats),
        "rules.csv": (ROOT / "data/qinghe/04-policy.csv").read_text(encoding="utf-8"),
    }
    for name in ["benchmark-card.md", "data-card.md", "changes.md"]:
        package[name] = (ROOT / "data/qinghe/release17" / name).read_text(encoding="utf-8")
    return (
        workshop(17, OPTIONS),
        dict(samples=rows, logs=logs, summary=summary, stats=stats),
        text,
        package,
    )
