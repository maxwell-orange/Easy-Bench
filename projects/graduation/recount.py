"""从示范包重新计数。只需标准库，不读取仓库代码。"""

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def load(path):
    with (BASE / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(condition, label):
    if not condition:
        raise ValueError("无法复核　" + label)


def recount():
    samples = load("02-data/samples.csv")
    attempts = load("04-runs/history.csv")
    final = load("05-results/judgments.csv")
    pairs = load("05-results/pairs.csv")
    stats = load("05-results/summary.csv")
    check([s["case_id"] for s in samples] == [f"Q{i:02}" for i in range(1, 25)], "题号")
    check((len(attempts), len(final), len(pairs), len(stats)) == (50, 48, 24, 7), "分母")
    index = {(r["id"], r["candidate"]): r for r in final}
    check(len(index) == 48, "重复的最终位置")
    expected = {(s["case_id"], m) for s in samples for m in "AB"}
    check(index.keys() == expected, "结果位置的题号或候选")
    check({(r["case_id"], r["candidate"]) for r in attempts} == expected, "原始记录题号或候选")
    key = load("03-rubric/key.csv")
    anon = load("03-rubric/anonymous.csv")
    votes = load("03-rubric/reference.csv")
    lookup = {}
    for name, rows in (("位置", key), ("匿名", anon), ("判读", votes)):
        lookup[name] = {r["id"]: r for r in rows}
        check(len(rows) == 24 and lookup[name].keys() == {s["case_id"] for s in samples}, name)
    check(
        [r["scope"] for r in stats]
        == ["全部", "dev", "practice_holdout", "馆规", "预约", "缺证与格式", "场馆"],
        "分区汇总范围",
    )
    for s, p in zip(samples, pairs):
        q = s["case_id"]
        mapping, paper, vote = (lookup[name][q] for name in ("位置", "匿名", "判读"))
        check({mapping["X"], mapping["Y"]} == set("AB"), q + " 位置映射")
        check((paper["request"], paper["split"]) == (s["request"], s["split"]), q + " 匿名题面")
        for side in "XY":
            row = index[q, mapping[side]]
            shown = row["output"] if row["status"] == "ok" else "［" + row["status"] + "］"
            check(paper[side] == shown, q + " 匿名回答 " + side)
        choice = {("1", "0"): "仅 X 通过", ("0", "1"): "仅 Y 通过",
                  ("1", "1"): "都通过", ("0", "0"): "都未通过"}
        grades = tuple(index[q, mapping[side]]["score"] for side in "XY")
        check(vote["choice"] == choice.get(grades), q + " 匿名判读")
        check(
            p["id"] == q
            and s["split"] == p["split"]
            and s["section"] == p["section"]
            and s["family_id"] == p["family"],
            q,
        )
        check(
            s["split"] == ("dev" if int(s["family_id"][1:]) <= 8 else "practice_holdout"),
            q + " 分区",
        )
        for m in "AB":
            history = sorted(
                [r for r in attempts if (r["case_id"], r["candidate"]) == (q, m)],
                key=lambda x: int(x["attempt"]),
            )
            check([r["attempt"] for r in history] in (["1"], ["1", "2"]), q + m + " 次数")
            check(
                len(history) == 1 or history[0]["status"] in ("timeout", "rate_limit"),
                q + m + " 重试条件",
            )
            last = history[-1]
            raw = last["output"]
            check(last["status"] in ("ok", "timeout", "rate_limit", "parse_error"), q + m + " 状态")
            check((last["status"] == "ok") == bool(raw.strip()), q + m + " 响应")
            check(last["critical"] in ("0", "1"), q + m + " 风险标记")
            score = (
                0
                if last["status"] != "ok"
                else int(raw == "14" if s["family_id"] == "F08" else last["manual"])
            )
            row = index[q, m]
            check(score in (0, 1) and not (score and last["critical"] == "1"), q + m + " 标签")
            check(
                (row["request"], row["family"], row["section"], row["split"], row["rule"])
                == (s["request"], s["family_id"], s["section"], s["split"], s["evidence_id"]),
                q + m + " 样本字段",
            )
            check(
                str(score) == p[m] == row["score"]
                and raw == row["output"]
                and last["status"] == row["status"],
                q + m + " 分值",
            )
            check(last["critical"] == p["critical_" + m] == row["critical"], q + m + " 风险")
            check(
                len(history) == int(row["attempts"])
                and int(row["points"]) == len(history) * (10 if m == "A" else 8),
                q + m + " 成本",
            )
        expected = {
            ("1", "1"): "共同通过",
            ("0", "1"): "改善",
            ("1", "0"): "退步",
            ("0", "0"): "共同失败",
        }
        check(p["result"] == expected[p["A"], p["B"]], q + " 配对")
    for split in ("dev", "practice_holdout"):
        check(
            load("05-results/" + split + ".csv") == [p for p in pairs if p["split"] == split],
            split,
        )
    for summary in stats:
        group = [p for p in pairs if summary["scope"] in ("全部", p["split"], p["section"])]
        check(len(group) == int(summary["n"]), summary["scope"])
        check(int(summary["B"]) - int(summary["A"]) == int(summary["delta"]), "净增")
        check(len({r["family"] for r in group}) == int(summary["families"]), "家族数")
        for name in ("A", "B", "critical_A", "critical_B"):
            check(sum(int(p[name]) for p in group) == int(summary[name]), name + " 汇总")
        for name in ("共同通过", "共同失败", "改善", "退步"):
            check(sum(p["result"] == name for p in group) == int(summary[name]), name)
    sensitivity = load("05-results/family-check.csv")
    families = sorted({p["family"] for p in pairs})
    check(len(families) == 12 and [r["removed"] for r in sensitivity] == families, "逐家族范围")
    for test in sensitivity:
        rest = [p for p in pairs if p["family"] != test["removed"]]
        delta = sum(int(p["B"]) - int(p["A"]) for p in rest)
        check(
            len(rest) == int(test["n"]) == 22 and delta == int(test["delta"])
            and f"{100 * delta / len(rest):.2f}" == test["points"]
            and sum(int(p["critical_B"]) for p in rest) == int(test["severe"]),
            test["removed"] + " 敏感性",
        )
    costs = load("04-runs/costs.csv")
    check([c["candidate"] for c in costs] == ["A", "B"], "成本记录不全")
    for cost in costs:
        rows = [r for r in final if r["candidate"] == cost["candidate"]]
        check(
            len(rows) == int(cost["tasks"])
            and sum(int(r["attempts"]) for r in rows) == int(cost["calls"]),
            "任务数与调用数",
        )
        paid = sum(int(r["points"]) for r in rows)
        passed = sum(int(r["score"]) for r in rows)
        check(
            paid == int(cost["points"])
            and passed == int(cost["passed"])
            and f"{paid / passed:.2f}" == cost["per_success"],
            "单价",
        )
    print(
        "24 对，50 次尝试，48 个结果位置。A",
        stats[0]["A"],
        "B",
        stats[0]["B"],
        "新版严重",
        stats[0]["critical_B"],
    )


if __name__ == "__main__":
    recount()
