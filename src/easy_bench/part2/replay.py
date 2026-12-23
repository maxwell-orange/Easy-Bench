"""第 08 章。按计划表重放，严格区分请求记录、人工标签和汇总。"""

import hashlib
import json
import platform

from ..scenarios import CASE_FIELDS, SPLIT_FIELDS, audit
from .common import CASES, CONFIG, DATA, ROOT, SPLIT, binary, csv_text, json_text, table

HISTORY = DATA / "08-history.csv"
HISTORY_FIELDS = "case_id candidate attempt status output manual critical note"
POLICIES = ("strict-v1", "relaxed-demo")
ARTIFACTS = ("run.json", "predictions.jsonl", "judgments.csv", "summary.md")


def inputs(cases=CASES, manifest=SPLIT, history=HISTORY, config=CONFIG, fault=None):
    batch = table(cases, " ".join(CASE_FIELDS), ["case_id"])
    splits = table(manifest, " ".join(SPLIT_FIELDS), ["case_id"])
    rules = table(ROOT / "data/qinghe/04-policy.csv", "id text", ["id"])
    issues = audit(batch, splits, {r["id"] for r in rules})
    if issues:
        raise ValueError(" / ".join(issues))
    expected = table(CASES, " ".join(CASE_FIELDS), ["case_id"])
    if sorted(batch, key=lambda x: x["case_id"]) != expected:
        raise ValueError("题面或金标准与当前历史响应版本不匹配")
    log = table(history, HISTORY_FIELDS, ["case_id", "candidate", "attempt"])
    cfg = json.loads(config.read_text(encoding="utf-8-sig"))
    if fault == "duplicate":
        log.append(log[0].copy())
    elif fault == "missing":
        log.pop()
    elif fault == "invalid":
        log[0]["manual"] = "2"
    elif fault == "config":
        cfg["mode"] = "unknown"
    return batch, splits, log, cfg


def validate(cfg):
    if not isinstance(cfg, dict):
        raise ValueError("配置应为 JSON 对象")
    # 不猜测不同协议下的历史标签。切换评分器通过单独参数进行。
    expected = dict(mode="offline-replay", data_version="qinghe-04-v1",
                    prompt_version="library-v1", candidates=["A", "B"],
                    model_versions={"A": "模拟旧版", "B": "模拟新版"},
                    sampling="未知", context_budget="未知", tool_budget="未知",
                    max_attempts=2, retry_on=["rate_limit", "timeout"],
                    format_policy="strict-v1", manual_policy="binary-v1")
    if cfg != expected or type(cfg["max_attempts"]) is not int:
        raise ValueError("配置与青禾回放协议不一致，请核对版本、模式、候选和重试设置")


def plan(batch, splits, log, cfg):
    validate(cfg)
    split = {r["case_id"]: r["split"] for r in splits}
    items = {}
    for row in log:
        q, model, step = (row[k] for k in ("case_id", "candidate", "attempt"))
        if q not in split or model not in cfg["candidates"] or step not in ("1", "2"):
            raise ValueError(f"{q}/{model} 未计划的响应或请求序号异常")
        group = items.setdefault((q, model), {})
        if int(step) in group:
            raise ValueError(f"{q}/{model} 请求重复")
        group[int(step)] = row

    tasks = []
    for case in sorted(batch, key=lambda r: r["case_id"]):
        q = case["case_id"]
        for model in cfg["candidates"]:
            attempts = items.get((q, model), {})
            if 1 not in attempts:
                raise ValueError(f"{q}/{model} 缺失响应记录")
            fmt = case["family_id"] == "F08"
            ordered = []
            for step, r in sorted(attempts.items()):
                if step == 2 and attempts[1]["status"] not in cfg["retry_on"]:
                    raise ValueError(f"{q}/{model} 不可在已作答或解析失败后重试")
                status = r["status"]
                if status not in ("ok", "rate_limit", "timeout", "parse_error"):
                    raise ValueError(f"{q}/{model} 未知状态")
                if status == "ok" and not r["output"].strip():
                    raise ValueError(f"{q}/{model} 成功响应为空")
                if status != "ok" and r["output"]:
                    raise ValueError(f"{q}/{model} 本教学包失败行不应有输出")
                manual = status == "ok" and not fmt
                if (manual and r["manual"] not in ("0", "1")) or (not manual and r["manual"]):
                    raise ValueError(f"{q}/{model} 人工分值异常")
                if r["critical"] not in ("0", "1") or (r["critical"] == "1" and
                        (r["manual"] != "0" or case["family_id"] != "F04")):
                    raise ValueError(f"{q}/{model} 严重标记冲突")
                if not r["note"].strip():
                    raise ValueError(f"{q}/{model} 缺少依据")
                ordered.append(r)
            tasks.append((case, split[q], ordered))
    return tasks


def judge(task, policy):
    case, split, attempts = task
    answer = attempts[-1]
    if policy not in POLICIES:
        raise ValueError("未识别的格式规则")
    if answer["status"] != "ok":
        score, route = 0, "failure"
    elif case["family_id"] == "F08":
        text = answer["output"]
        if policy == "relaxed-demo":
            text = text.removesuffix("。").removesuffix("天").strip()
        score, route = int(text == case["reference"]), policy
    else:
        score, route = binary(answer["manual"]), "manual"
    return dict(case_id=case["case_id"], family_id=case["family_id"], split=split,
                candidate=answer["candidate"], attempts=len(attempts), status=answer["status"],
                route=route, score=score, critical=binary(answer["critical"]), note=answer["note"])


def observations(task):
    case, _, attempts = task
    for row in attempts:
        yield dict(case_id=case["case_id"], candidate=row["candidate"], attempt=int(row["attempt"]),
                   request=case["request"], status=row["status"], output=row["output"])


def summary(judgments, policy):
    lines = ["# 青禾回放 · 教学模拟", "", f"格式规则 {policy}，人工标签按 binary-v1 回放。",
             "失败保留在计划分母内。重试不增加题数。", ""]
    for model in ("A", "B"):
        rows = [r for r in judgments if r["candidate"] == model]
        points = sum(r["score"] for r in rows)
        risks = [r["case_id"] for r in rows if r["critical"]]
        failures = [r["case_id"] for r in rows if r["status"] != "ok"]
        lines.append(f"- {model}　通过 {points}/{len(rows)}（{points/len(rows):.2%}），"
                     f"请求 {sum(r['attempts'] for r in rows)} 次，最终失败 {'、'.join(failures) or '无'}，"
                     f"严重错误 {'、'.join(risks) or '无'}")
    lines += ["", "固定回放只检验流程。两种评分协议不能混报。"]
    return "\n".join(lines)+"\n"


def run(source, policy="strict-v1", out=None, stop_after=None, resume=False):
    """停在完整任务边界。恢复时重验已完成部分，再处理剩余记录。"""
    tasks = plan(*source)
    if policy not in POLICIES:
        raise ValueError("评分协议错误")
    if stop_after is not None and (not out or not 1 <= stop_after < len(tasks) or resume):
        raise ValueError("--stop-after 需要新输出目录和 1～47 的整数")
    if resume and not out:
        raise ValueError("--resume 必须指定未完成目录")
    fingerprint = hashlib.sha256(json_text([source, policy]).encode("utf-8")).hexdigest()
    checkpoint = out / "checkpoint.json" if out else None
    done = []
    if resume:
        if out.is_symlink() or checkpoint.is_symlink() or set(out.iterdir()) != {checkpoint}:
            raise ValueError("恢复目录只能包含本程序的未完成检查点")
        state = json.loads(checkpoint.read_text(encoding="utf-8"))
        if not isinstance(state, dict) or state.get("input_id") != fingerprint:
            raise ValueError("检查点输入或规则已变化，请换新目录运行")
        saved = state.get("done")
        if not isinstance(saved, list) or not 0 < len(saved) < len(tasks):
            raise ValueError("检查点结果不完整或已更改")
        # JSON 存盘时按键排序，校验后沿用 judge 的原始列序导出 CSV。
        done = [judge(t, policy) for t in tasks[:len(saved)]]
        if json_text(saved) != json_text(done):
            raise ValueError("检查点结果不完整或已更改")
    elif out:
        out.mkdir(parents=True, exist_ok=False)
    for task in tasks[len(done):]:
        done.append(judge(task, policy))
        if stop_after == len(done):
            checkpoint.write_text(json_text(dict(input_id=fingerprint, done=done)), encoding="utf-8")
            return f"已保存 {len(done)} 条判断。用相同输入加 --resume 继续。"
    result = summary(done, policy)
    if out:
        settings = dict(source[3], input_id=fingerprint, active_format_policy=policy,
                        protocol_version="replay-v1", planned=len(tasks),
                        runtime=platform.python_implementation() + " " + platform.python_version())
        stream = "".join(json.dumps(r, ensure_ascii=False)+"\n" for t in tasks for r in observations(t))
        for name, text in zip(ARTIFACTS, (json_text(settings), stream, csv_text(done), result)):
            with (out / name).open("x", encoding="utf-8", newline="\n") as f:
                f.write(text)
        if resume:
            checkpoint.unlink()
    return result
