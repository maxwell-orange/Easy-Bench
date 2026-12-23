"""把内容与格式分开测。六条规则仅适用于本章的小型协议。"""
import re
import json
from decimal import Decimal, InvalidOperation
from .common import read, SOL, table, keyed, question, csv_text


def object_only(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("重复键")
    return dict(pairs)


def check(task, raw, loose=False):
    text = raw.strip() if loose else raw
    if task == "C1":
        number = raw.strip().removesuffix("。").removesuffix("天").strip()
        content = bool(re.fullmatch(r"0*14", number))
        fmt = bool(re.fullmatch(r"[0-9]{2}", number if loose else text))
    elif task == "C2":
        content = raw.strip().upper() == "CLOSED"
        fmt = (text.upper() if loose else text) in ("OPEN", "CLOSED")
    elif task == "C3":
        content = raw.split() == ["09:00", "18:00"]
        clock = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
        fmt = bool(re.fullmatch(clock + (r"\s+" if loose else "\n") + clock, text))
    elif task == "C4":
        try:
            obj = json.loads(raw, object_pairs_hook=object_only, parse_float=Decimal)
        except (ValueError, RecursionError, InvalidOperation):
            return 0, 0
        if not isinstance(obj, dict):
            return 0, 0
        value = obj.get("days")
        content = value in (14, "14")
        fmt = set(obj) == {"days"} and (type(value) is int or
              (loose and isinstance(value, str) and bool(re.fullmatch(r"[0-9]+", value))))
    elif task == "C5":
        norm = raw.strip().replace("：", ":")
        content = norm == "18:00"
        fmt = bool(re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", norm if loose else text))
    elif task == "C6":
        content = bool(re.fullmatch(r"#?0*6", raw.strip()))
        fmt = bool(re.fullmatch(r"#[0-9]{1,2}" if loose else r"#[0-9]{2}", text))
    else:
        raise ValueError("未知约束编号")
    return int(content), int(fmt)


def mark(prediction, gold):
    return {(1, 1): "TP", (1, 0): "FP", (0, 1): "FN", (0, 0): "TN"}[prediction, gold]


def audit(rows, gold, loose):
    results = []
    for row in rows:
        content, fmt = check(row["task"], row["output"], loose)
        key = row["id"]
        truth = int(gold[key]["gold"])
        results.append(dict(id=key, content=content, format=fmt, passed=content*fmt,
                            gold=truth, cell=mark(content*fmt, truth)))
    return results


def challenge():
    rows = read("09-check.csv", "id task output")
    truth = keyed(table(SOL[9] / "check-key.csv", "id gold", ["id"]), [r["id"] for r in rows])
    result = []
    for row in rows:
        raw, key = row["output"], row["id"]
        old = int(raw.strip().removesuffix("。") == "14" if row["task"] == "C1"
                  else raw == '{"days":14}')
        new = int(all(check(row["task"], raw)))
        g = int(truth[key]["gold"])
        result.append(dict(id=key, gold=g, old=old, new=new, before=mark(old,g), after=mark(new,g)))
    return result


def lesson():
    spec = read("09-tasks.csv", "id request content format")
    rules = keyed(spec, ["C"+str(i) for i in range(1, 7)])
    rows = read("09-outputs.csv", "id task output")
    keyed(rows, [t+x for t in rules for x in "abc"])
    truth = keyed(table(SOL[9] / "gold.csv", "id gold reason", ["id"]), [r["id"] for r in rows])
    items = []
    for r in rows:
        key = r["id"]
        if key[:-1] != r["task"]:
            raise ValueError("任务与回答错位")
        g = truth[key]
        rule = rules[r["task"]]
        items.append(question(key, rule["request"], "回答原文（显示转义）\n"+json.dumps(r["output"],ensure_ascii=False),
                              ["通过","未通过"], "通过" if g["gold"]=="1" else "未通过",
                              g["reason"]+"　"+rule["content"]+"，"+rule["format"]+"。"))
    strict, relaxed = [audit(rows, truth, flag) for flag in (False, True)]
    lines = []
    for name, tests in [("严格",strict), ("宽松",relaxed)]:
        total = sum(r["content"]+r["format"] for r in tests)
        hits = sum(r["passed"] for r in tests)
        counts = [sum(r["cell"] == label for r in tests) for label in ("TP","FP","FN","TN")]
        lines.append(f"{name}　逐约束 {total}/36，整答 {hits}/18，TP FP FN TN 为 {counts}")
    files = {"constraints.csv":csv_text(spec), "strict.csv":csv_text(strict), "relaxed.csv":csv_text(relaxed)}
    return items, dict(strict=strict, relaxed=relaxed), "\n".join(lines), files
