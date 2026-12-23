"""选修。用 lm-eval 0.4.10 在本地重放二十个响应，不下载模型或数据集。"""

import os
import sys
from pathlib import Path
from importlib.metadata import version

os.environ.update(HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from easy_bench.part5 import parity


def run(mode):
    if version("lm-eval") != "0.4.10":
        raise RuntimeError("请在单独环境使用 lm-eval==0.4.10")
    from datasets import Dataset, DatasetDict
    from lm_eval.api.model import LM
    from lm_eval.api.task import ConfigurableTask
    from lm_eval.evaluator import evaluate

    records = [
        dict(id=r["case_id"], prompt="只输出规范短答。\n" + r["request"], target=r["reference"])
        for r in parity.cases()[:20]
    ]
    events = parity.group(parity.attempts(mode), [r["id"] for r in records])
    replay = {r["prompt"]: events[r["id"]][-1]["raw"] for r in records}
    if len(replay) != len(records):
        raise ValueError("提示不唯一，不能按提示回放")

    def data(**kwargs):
        return DatasetDict(test=Dataset.from_list(records))

    def process(doc, results):
        # 本题没有空参考。超时对应空串，保留该任务并计 0。
        return {"exact_match": float(bool(results[0]) and results[0] == doc["target"])}

    class FixedLM(LM):
        def generate_until(self, requests, **kwargs):
            return [replay[req.args[0]] for req in requests]

        def loglikelihood(self, *args, **kwargs):
            raise NotImplementedError

        def loglikelihood_rolling(self, *args, **kwargs):
            raise NotImplementedError

    name = "qinghe_short"
    task = ConfigurableTask(
        config=dict(
            task=name,
            output_type="generate_until",
            custom_dataset=data,
            test_split="test",
            doc_to_text="prompt",
            doc_to_target="target",
            num_fewshot=0,
            generation_kwargs=dict(until=["\n"], do_sample=False),
            process_results=process,
            metric_list=[dict(metric="exact_match", aggregation="mean", higher_is_better=True)],
        )
    )
    result = evaluate(lm=FixedLM(), task_dict={name: task}, bootstrap_iters=0, log_samples=True)
    scores = result["samples"][name]
    actual = {s["doc"]["id"]: int(s["exact_match"]) for s in scores}
    expected = {r["id"]: r[mode + "_strict"] for r in parity.lesson()[1]["pairs"]}
    if (
        len(scores) != 20
        or actual != expected
        or result["results"][name]["exact_match,none"] != sum(expected.values()) / 20
    ):
        raise ValueError("逐题结果或总体分数不一致")
    print(mode, "lm-eval 0.4.10", sum(actual.values()), "/ 20，逐题一致")


if __name__ == "__main__":
    for candidate in "AB":
        run(candidate)
