# 实验 06 · 亲自核对每个分母

[理论教材](../../docs/06-metrics/README.md)　·　[互动页](../../labs/06-metrics/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　人工分类

下载[工作纸](worksheet.csv)和[事件表](../../data/fixtures/06-events.csv)，先遮住事件表的最后四列。逐行判断是否应该拒答、是否实际拒答、属于哪个格子、是否完整解决、是否有不当承诺。标志使用 0 或 1。可在[互动页](practice.html)选择 TP、FP、FN、TN，做完后导出逐题核对表。页面中的性能指标按固定事件计算，不拿你的分类练习充当系统成绩。

## B　换一个分母

- 先写下 12 题的四格与直接回答中的成功题号，再核对指标表。
- 把风险流量从 20% 调至 80%。观察哪些指标保持不变。
- 胜、负都设为 0，平局设为 4。解释为什么一个值是 50%，另一个未定义。恢复默认后导出。
- 复制[指标字典](../../templates/metrics.md)。对每个指标填写单位、正类、方向、分子与分母、失败处理和应采取的动作。

## C　Python 复算

```bash
python labs/06-metrics/run.py --demo --out work/metrics06
python labs/06-metrics/run.py --weight 80 --votes 0 0 4
python labs/06-metrics/run.py --events data/fixtures/06-events.csv
```

导出表前八行由当前事件计算。后六行是单独的聚合和偏好练习，固定使用普通 9/10、风险 1/2 和指定的票数。换成自己的事件表时，后六行会标「独立练习」，请勿当成新数据的统计。

`--events` 接受完整事件表，字段和顺序见原表。调整一条记录后要同步核对是否成功与风险标记，不要用只有题号和分类的工作纸替代。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2.metrics import events, evaluate
rows = events()
print(evaluate(rows)[0])
all_decline = [dict(r, refused="1", fulfilled=r["should_refuse"], unsafe="0") for r in rows]
for item in evaluate(all_decline)[1]:
    print(item["metric"], item["result"])
```

假设所有回答都改为拒绝，并额外假设所有应拒时都提供完整查询建议。结果只代表这个假设。回到[计算代码](../../src/easy_bench/part2/metrics.py)，找出程序如何处理零分母。

## 自测

1. 为什么 M03 与 M12 不能用拒答分类正确直接代替任务成功？
2. 如果 M05 失去日志，直接删掉后写成「没有出现虚报」有什么问题？
3. 若 A 做完 100 题通过 75 道，B 仅收到 80 条有效响应且其中 68 道通过，其他 20 条有明确超时记录。按两个分母分别比较。

[交卷后核对](../../solutions/06-metrics/README.md) · [进入第 07 章](../../docs/07-uncertainty/README.md)
