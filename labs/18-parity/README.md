# 实验 18 · 把二十个位置一一对上

[理论教材](../../docs/18-parity/README.md)　·　[互动页](../../labs/18-parity/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　表格路线

打开[互动页](practice.html)，按首处分歧判断 20 题。纸笔版用[A 日志](../../data/fixtures/18-A.csv)、[B 日志](../../data/fixtures/18-B.csv)、[第 17 章参考](../../solutions/17-benchmark/samples.csv)和[工作纸](worksheet.csv)。保留原始空白和标点。按 id、attempt 排序，取每题末行检查输出，另对所有行求用量。题号和时间均按文本原样读入，算术列再转数值。

先找 Q03 的两条记录，手算第一段输出等待和最终耗时。交卷后把 B 输入和输出费率都设为 0，再恢复。当前成本下载会随费率调整，默认性能表保持原记录。用 `input_rate_per_1000` 与 `output_rate_per_1000` 核对当时的每千单位价格。两项费率都调到 0 后，B 的用量仍然保留，费用应为 0。

## B　复算与独立检查

尝试实现一个按题号分组的函数。反转输入后结果必须保持不变。删除 Q03 的第一次尝试时须拒绝计算。再看[参考实现](../../src/easy_bench/part5/parity.py)。

```bash
python labs/18-parity/run.py --demo --out work/parity18
python labs/18-parity/run.py --work solutions/18-parity/worksheet.csv
```

```python
import sys
sys.path.insert(0,"src")
from easy_bench.part5.parity import attempts, group, cases, billing, RATES
ids = [r["case_id"] for r in cases()[:20]]
for mode in "AB":
    log = attempts(mode)
    groups = group(log,ids)
    assert groups == group(log[::-1],ids)
    print(mode,len(log),len(groups),billing(mode,groups["Q03"],RATES[mode]))
```

## C　选修框架

已装标准库即可完成上面两条路线。想亲自接入框架时看[隔离环境步骤](../../extras/harness18.md)和[适配器](../../extras/harness18.py)。安装需访问 Python 软件包源。运行阶段使用本地记录，禁用在线数据下载，无需模型账户。没有安装条件时，用上面的程序和[对齐表](../../solutions/18-parity/parity.csv)对照同一批题。

## 复核题

1. 交代两份日志各有多少个尝试、多少个任务、多少个可测首字时间，说明 Q20 的分母。
2. 找错。「B 的统一前后都是 17 分，因此 20 个标签都正确。」给出两行证据。
3. 如果只移除 A 的首次限流成本，总额会少多少？如果全都失败呢？
4. 假如把并发改为 5，直接把总时长除以 5 合理吗？完成 B7 的一张[证据卡](../../templates/evidence-card.md)。无法联网时把 A、B 当作匿名配置，标明发布日期与真实模型身份未知。

[交卷后核对](../../solutions/18-parity/README.md) · [进入第 19 章](../../docs/19-acceptance/README.md)
