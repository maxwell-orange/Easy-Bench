"""成组对照、跨集文本筛查、模板基线与版本对照。"""

from difflib import SequenceMatcher
from .common import read, question, fraction, csv_text

OPTIONS = ["三问全对", "仅改写错", "仅变体错", "多处或原题错"]


def evaluate(row):
    """是否改口和是否正确分别判定，避免稳定地答错也获得满分。"""
    a, b, c = row["out"], row["paraphrase"], row["counter"]
    old, new = row["gold"], row["new_gold"]
    if old == new or not all(s.strip() for s in (a, b, c, old, new)):
        raise ValueError("条件变体必须改变参考结论，且不能缺答")
    right = (a == old, b == old, c == new)
    if all(right):
        category = 0
    elif right == (True, False, True):
        category = 1
    elif right == (True, True, False):
        category = 2
    else:
        category = 3
    return dict(
        id=row["id"],
        style=row["style"],
        original_ok=int(right[0]),
        rewrite_ok=int(right[1]),
        changed_ok=int(right[2]),
        invariant=int(a == b),
        responded=int(a != c),
        pair_ok=int(right[0] and right[1]),
        all_ok=int(all(right)),
        diagnosis=OPTIONS[category],
    )


def normalize(s):
    return "".join(c for c in s.casefold() if c.isalnum())


def overlaps(threshold=0.8, *, raw=False):
    if not 0 <= threshold <= 1:
        raise ValueError("相似度阈值须在 0～1")
    records = read("16-overlap.csv", "id split text label")
    result = []
    for a in records:
        for b in records:
            if a["split"] != "dev" or b["split"] != "test":
                continue
            score = SequenceMatcher(
                None, normalize(a["text"]), normalize(b["text"]), autojunk=False
            ).ratio()
            result.append(
                dict(
                    dev=a["id"],
                    test=b["id"],
                    ratio=score if raw else f"{score:.4f}",
                    flag=int(score >= threshold),
                    same_label=int(a["label"] == b["label"]),
                )
            )
    return result


def shortcut():
    rows = read("16-shortcut.csv", "id split tag text target")
    # 映射只能从开发集建立。本教材只允许一个标记对应唯一标签。
    mapping = {}
    for row in rows:
        if row["split"] == "dev":
            if mapping.setdefault(row["tag"], row["target"]) != row["target"]:
                raise ValueError("开发集标记对应多个标签，请改用其他基线")
    if any(row["tag"] not in mapping for row in rows):
        raise ValueError("测试集中出现了开发集没有的标记")
    return [
        dict(r, pred=mapping[r["tag"]], correct=int(mapping[r["tag"]] == r["target"]))
        for r in rows
    ]


def version_check():
    # 同一份输出，对照 2025 年与 2026 年小会议室政策。
    from .retrieval import documents, valid

    docs = {r["id"]: r for r in documents()}
    result = []
    for day in ["2025-12-31", "2026-01-01"]:
        active = [k for k in ("D6", "D7") if valid(docs[k], day)]
        if len(active) != 1:
            raise ValueError("请核对小会议室政策版本")
        expected = {"D6": "否", "D7": "是"}[active[0]]
        result.append(
            dict(
                day=day,
                policy=active[0],
                reply="是",
                gold=expected,
                correct=int(expected == "是"),
            )
        )
    return result


def lesson(threshold=0.8):
    triples = read(
        "16-triples.csv",
        "id rule style original rewrite changed gold new_gold out paraphrase counter reason",
    )
    rows = [evaluate(t) for t in triples]
    items = []
    for t, r in zip(triples, rows):
        body = "\n".join(
            a + "　" + t[k] + " → " + t[o]
            for a, k, o in (
                ("原题", "original", "out"),
                ("改写", "rewrite", "paraphrase"),
                ("变体", "changed", "counter"),
            )
        )
        items.append(
            question(
                t["id"],
                "按馆规复判 · " + t["rule"],
                body,
                OPTIONS,
                r["diagnosis"],
                "参考顺序　"
                + "、".join([t["gold"], t["gold"], t["new_gold"]])
                + "。"
                + t["reason"],
            )
        )
    overlap = overlaps(threshold)
    baseline = shortcut()
    versions = version_check()
    names = {
        "original_ok": "原题",
        "rewrite_ok": "改写",
        "changed_ok": "条件变化",
        "invariant": "保持不变",
        "responded": "回答改变",
        "pair_ok": "两问都对",
        "all_ok": "三问全对",
    }
    lines = [v + " " + fraction(sum(r[k] for r in rows), len(rows)) for k, v in names.items()]
    lines.append(
        "跨集待复核 " + "、".join(r["dev"] + "/" + r["test"] for r in overlap if r["flag"])
    )
    corpus = read("16-overlap.csv", "id split text label")
    return (
        items,
        dict(
            triples=triples,
            rows=rows,
            overlap=overlap,
            ratios={f"{r['dev']}/{r['test']}": r["ratio"] for r in overlaps(threshold, raw=True)},
            baseline=baseline,
            versions=versions,
            corpus=corpus,
        ),
        "\n".join(lines),
        {
            "robustness.csv": csv_text(rows),
            "similarity.csv": csv_text(overlap),
            "shortcut.csv": csv_text(baseline),
            "versions.csv": csv_text(versions),
        },
    )
