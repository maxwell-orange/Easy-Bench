# 实验 17 · 从 24 题到可交接的任务包

[理论教材](../../docs/17-benchmark/README.md)　·　[互动页](../../labs/17-benchmark/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先交原判，再做四题小试

打开[离线练习](practice.html)对八条维护请求作判断。纸笔使用[工作纸](worksheet.csv)和[题面](../../data/fixtures/17-review.csv)，先遮住 choice 与 reason。按[任务卡](../../data/qinghe/release17/benchmark-card.md)给同伴准备 Q03、Q04、Q06、Q08 的请求与规则，保留他第一次给出的答复。自己演练时标记自查。

在结果区选择开发区和保留区，找出两条规则在保留区的差异。再选 Q05 与 Q13，圈出决定命中的文字。按题记录通过基线数，先手算 Q03 的 gap。

## B　实现与核对

先试写一个只接收 request 的函数。要求同时见到预约与续借时处理例外，只给出「最多续借几次」时返回一次。加一个含否定的反例。再看[规则代码](../../src/easy_bench/part5/benchmark.py)。

```bash
python labs/17-benchmark/run.py --demo --out work/release17
python labs/17-benchmark/run.py --work solutions/17-benchmark/worksheet.csv
```

个人核对时替换最后的路径。第一次导出后从新目录打开任务卡。请同伴只用表格筛选 baseline 和 split，按 correct 求和，核对 72 条位置信息。代码路线在根目录独立计算。

```python
import sys
sys.path.insert(0,"src")
from easy_bench.part5.benchmark import cases, baseline, BASELINES, predict
rows=cases()
logs=baseline(rows)
for name in BASELINES:
    print(name, sum(r["correct"] for r in logs if r["baseline"]==name))
for q in ["普通书最多续借几次？","已被预约还能续借吗？","没有被预约且没续过，可以续借吗？"]:
    print(q, predict(q, BASELINES[-1]))
```

## C　申诉与找错

1. 有人认为「限定条件 21/24，已经掌握了 87.5% 的真实读者需求」。写出两项不成立的前提。
2. 只在 Q20 增加识别「伞」的规则，下一次能否仍把 F10 作为未见题？给出维护动作。
3. 同一题人工判过、机器判错，是否一定有一方弄错了？举出题号。
4. 填[发布前清单](../../templates/benchmark-release.md)。选做 B9，从[评测资讯](https://benchhub.wiki/news/)找到一次规则更新，回到[基准检索](https://benchhub.wiki/explore)和原始公告记录适用日期及受影响的报告。只读公开页面，不提交作业。离线改用第 13 章 D6 与 D7。

[交卷后核对](../../solutions/17-benchmark/README.md) · [进入第 18 章](../../docs/18-parity/README.md)
