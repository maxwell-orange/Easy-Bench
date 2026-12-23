# 实验 08 · 从 CSV 到可复核的报告

[理论教材](../../docs/08-runner/README.md)　·　[互动页](../../labs/08-runner/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

从[离线页](practice.html)先走一次无故障回放，点「查看格式题 Q08」。保持原始回答不变，切换到宽松反例并再次执行。选择 Q10/B 看重试，选择 Q23/A 看解析失败。导出判断表，在另一份副本里列出改判题号。

## A　读表与最小计算

在仓库根目录运行以下片段。第 00 章程序直接使用 8 道题的人工标签。这里从外部文件构建计划，先处理执行状态和评分路径，再算分子分母。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2 import replay
source = replay.inputs()
tasks = replay.plan(*source)
rows = [replay.judge(t, "strict-v1") for t in tasks]
print(len(tasks), sum(r["attempts"] for r in rows))
for name in ("A", "B"):
    scores = [r["score"] for r in rows if r["candidate"] == name]
    print(name, sum(scores), len(scores))
```

读[回放主程序](../../src/easy_bench/part2/replay.py)，把以上四个操作定位到原函数。分别找出严格比较原文的那一行和读取人工标签的那一行。

### 自己写出三条判分路径

现在只借用程序已经验证过的任务列表。自己写一个 `score`，接收题目、分区和尝试列表组成的三元组，返回整数 0 或 1。先盖住下面的代码，按顺序考虑三种情况。

1. 最后一条状态为失败。此时能否把空白人工标签转成数字？
2. 需要精确匹配。直接比较原始字符串时，`14 天` 和 `14` 是否相等？
3. 其余普通题已经有人判分。字符串 `"0"` 转成整数和转成布尔值有什么区别？

<details>
<summary>写完后展开一份可运行的实现和逐题核对</summary>

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2 import replay

def score(task):
    case, split, attempts = task
    last = attempts[-1]
    if last["status"] != "ok":
        return 0
    if case["family_id"] == "F08":
        return int(last["output"] == case["reference"])
    return int(last["manual"])

tasks = replay.plan(*replay.inputs())
for task in tasks:
    expected = replay.judge(task, "strict-v1")
    assert score(task) == expected["score"], (expected["case_id"], expected["candidate"])
print(len(tasks), "条逐题判分一致")
```

`attempts[-1]` 取得排好序的最后一次尝试。`split` 记录数据分区，判分时不应根据它改变难度。这里可以直接转整数，因为 `plan` 已检查字段。非空字符串 `"0"` 在布尔判断中为真，写成 `int(bool(last["manual"]))` 会把大量失败错算成通过。尝试只改这一行，再运行，看看第一处差异落在哪一题。对照后恢复原式。

</details>

## B　建立两次完整运行

```bash
python labs/08-runner/run.py --demo --out work/strict08
python labs/08-runner/run.py --policy relaxed-demo --out work/relaxed08
```

使用第 04 章自己的导出时，先将文件放进 `work`，再运行下面的命令。它们须来自同一版青禾题库。

```bash
python labs/08-runner/run.py --cases work/cases.csv --manifest work/split-manifest.csv --history data/fixtures/08-history.csv --config data/manifests/08-replay.json --out work/from04
```

先比较两个目录的原始预测，再比较逐题分数。用以下脚本找出变动位置。

```python
from pathlib import Path
import csv
def read_run(name):
    folder = Path("work") / name
    with (folder / "judgments.csv").open(encoding="utf-8-sig", newline="") as f:
        return {(x["case_id"], x["candidate"]): x["score"] for x in csv.DictReader(f)}

a = read_run("strict08")
b = read_run("relaxed08")
assert a.keys() == b.keys()
print([key for key in a if a[key] != b[key]])
print(Path("work/strict08/predictions.jsonl").read_bytes() == Path("work/relaxed08/predictions.jsonl").read_bytes())
```

## C　故意破坏输入

下面四次运行应该分别失败并返回非零状态。它们只操作内存副本，不改原始材料。逐条执行，记下哪一行触发、为什么不能继续、需要向谁补证。

```bash
python labs/08-runner/run.py --fault duplicate
python labs/08-runner/run.py --fault missing
python labs/08-runner/run.py --fault invalid
python labs/08-runner/run.py --fault config
```

## D　恢复实验

```bash
python labs/08-runner/run.py --out work/resume08 --stop-after 13
python labs/08-runner/run.py --out work/resume08 --resume
```

在两条命令之间可以先加 `--policy relaxed-demo` 尝试恢复，预期拒绝。然后按原命令恢复。对照 `work/strict08`，在同一解释器下四份文件应完全一致。已经完成的目录不能再作为空目录使用，保留旧结果并换新目录名。

## E　可选适配器

```bash
python labs/08-runner/adapter.py --max-calls 1
python labs/08-runner/adapter.py --max-calls 2 --input-budget 64 --out work/usage08.json
```

第一行预计超限，在实际调用前停止。第二行使用[模拟函数](adapter.py)处理两条自建提示，记录输入输出字符数。没有真实接口、密钥或费用。

## 复核题

1. 总共 50 次请求，为什么只有 48 个判定？若把所有失败行删除，两个版本的分母会怎么变？
2. 哪三个位置因为宽松规则改变分数？这能说明模型更新了吗？
3. 为什么 Q24/B 的超时可以计 0，而故障演练中的 Q24/B 缺行必须报错？
4. 如果两个版本总分一样，怎样验证它们的错误分布也一样？

[交卷后核对](../../solutions/08-runner/README.md) · [提交篇末作品 B](../../projects/part2.md)
