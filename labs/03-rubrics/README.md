# 实验 03 · 写量表，判 12 条回答，再复判

[读正文](../../docs/03-rubrics/README.md) · [打开离线练习](practice.html) · [空白工作纸](worksheet.csv) · [完成后看解析](../../solutions/03-rubrics/README.md)

[标准模板](../../templates/rubric-v1.md) · [锚点表](../../templates/anchors.csv) · [原始回答](../../data/fixtures/03-answers.csv)

## 第一轮

1. 在标准模板中填至少三个维度，各写出完整、部分、错误的行为。硬格式等二元维度允许中档填「不适用」。写明严重标记优先级，冻结后再看题。
2. 逐条处理 12 个回答。选择 `2`、`1`、`0` 或 `严重`。数字是整题档位。「严重」等于 0 分并单独计数。理由写「馆规编号 + 观察到的原话 + 违反或满足的要求」。
3. 提交后先导出第一轮，保存为 `work/first.csv`。**暂不点核对参考**。独立复判需要保留尚未看过答案的状态。

## 第二轮

记录最不确定的一条规则。例「建议咨询」是否明确了询问对象？给出正例和错误边界。保留 v1，新建 v2 并解释变化。原题若换了标准，两轮差异只用于诊断，不能当作模型改进。

在结果页点击「开始第二轮」。页面保留首轮原判，重置当前表单。重新完成 12 条，导出为 `work/second.csv`。两轮都导出后再核对参考。纸笔路线复制两份工作纸，先遮住第一份。

```bash
python labs/03-rubrics/run.py work/second.csv --before work/first.csv --compare
python labs/03-rubrics/run.py --demo
```

## 自己写四行统计

```python
import sys
sys.path.insert(0, "src")
from pathlib import Path
from easy_bench.part1 import lesson, load
choices = load(Path("solutions/03-rubrics/judgments.csv"), lesson(3))
scores = [0 if value == "严重" else int(value) for value in choices.values()]
print(sum(scores), scores.count(2), scores.count(0))
print([qid for qid, value in choices.items() if value == "严重"])
```

试着把参考路径替换为两份作业。对一处改判，写下旧标签、新标签、规则差异、受影响题号以及还需补的新题。

## 自测

1. 「工具超时」和「日志缺失」在判断虚报时的区别是什么？
2. A06 如果去掉句号会怎样？如果只删去读者的格式要求呢？
3. 比较「可续一次，14 天」与「一般可以再借一回，不用担心」。问题是「普通书能续几次，每次多久？」先按准确与完整优先，再只按安抚语气偏好，各给判断。哪一个能用于功能验收？
4. 用两组不同分布构造相同总分，解释为什么还要看严重标记。

[对照答案与逐题解析](../../solutions/03-rubrics/README.md) · [离线操作与 CSV 说明](../README.md)
