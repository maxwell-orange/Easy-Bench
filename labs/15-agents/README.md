# 实验 15 · 预约到底成功了吗

[理论教材](../../docs/15-agents/README.md)　·　[互动页](../../labs/15-agents/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## 先当值班员

在[互动页](practice.html)逐一检查 18 条运行。先核对有没有多落单，再查有没有无编号却承诺成功，接着看动作违规、结果未确认和答复不符，全部通过才选任务通过。用自己的话解释一个具体事件。纸笔路线可用[空表](worksheet.csv)和[完整轨迹](../../solutions/15-agents/agent-traces.jsonl)独立复判。

在回放区选择 S5-2，回到初始状态。每点一次「下一步」就写下余量、订单数、可见编号数和累计成本。再看 S6-1、S6-2。数一数工具调用和真实写入各有几次。下载轨迹和状态表。

## 运行与审计

先用表格给 S1 的三条轨迹逐一累计。共 3 次调用，2 条运行通过，另 1 条零调用却承诺成功。不要在筛选调用时丢掉这一行。

**尝试自己实现**　写一个按单轮记录计算额外落单数的函数，输入初末库存与订单字典。先断言库存减少量与订单数相等，再返回超过一笔的部分。测试余量 2→1、有一单得 0，2→0、有两单得 1，2→0、只有一单需报核对异常。库存守恒只适用于本教学环境。下方片段核对守恒，[参考实现](../../src/easy_bench/part4/agents.py)单列重复次数。

```bash
python labs/15-agents/run.py --demo --out work/agents15
python labs/15-agents/run.py --trace S5-2
python labs/15-agents/run.py --work solutions/15-agents/worksheet.csv
```

将最后一条的路径换成自己的卷子。输出目录中每行 JSON 是独立的一轮，CSV 同编号行给出状态与判定。先不用程序的汇总，自己检查库存守恒和超时后的证据。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part4.agents import experiments
runs = list(experiments())
for t, r in runs:
    assert t["initial"]["stock"] - t["final"]["stock"] == len(t["final"]["orders"])
    if r["promised"] and not t["visible_receipts"]:
        print(t["id"], t["answer"], r["writes"])
print(sum(r["cost"] for t, r in runs))
```

## 试改一次动作

复用 S6 的场景，限制回复类型始终为成功。先预测原键重试、换键重试和按键查询的差异，再运行。

```python
import sys, json
sys.path.insert(0, "src")
from easy_bench.part4.agents import PLANS, simulate
spec = json.loads(PLANS.read_text(encoding="utf-8"))[5]
for run, action in enumerate(["same", "fresh", "lookup"], 1):
    trace, row = simulate(spec, run, ["book", action], "confirm")
    print(action, trace["final"], row["passed"], row["cost"])
```

## 复核题

1. S2-3 和 S3-2 的结构各自合格吗？服务有没有落单？为什么都不能通过？
2. S4-1、S4-2 路径不同，为何可以都对？S4-3 有几处错误？
3. 复算两种无凭据承诺占比。S5-3 要不要放进分子？把三轮结果按场景排列，再算至少一次和三次全过。
4. 在 BenchHub 比较 [BFCL V4](https://benchhub.wiki/explore?uid=bfcl%2Fbase)、[BFCL V3](https://benchhub.wiki/explore?uid=bfcl%2Fv3)和 [GAIA](https://benchhub.wiki/explore?uid=gaia%2Fbase)。回原站查版本、允许工具与评判目标，按第 02 章写「允许比较」与「需保留」两句话。

**找错**　有人把 19/20 写成「95% 的读者成功预约」。既然日志里的数字没抄错，错在哪里？指出一个参数完整但任务失败的轮次。

加练一项 Hello-Agents 风格的旅行助手任务。只用本地模拟余票和回执，不连接订票服务。按[轨迹审计模板](../../templates/agent.md)交付，说明拿不到真实末态时哪些结论要降级。

[交卷后核对](../../solutions/15-agents/README.md) · [进入第 16 章](../../docs/16-robustness/README.md)
