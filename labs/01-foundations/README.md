# 实验 01 · 固定输入，追查一次虚报

[读正文](../../docs/01-foundations/README.md) · [打开离线练习](practice.html) · [空白工作纸](worksheet.csv) · [完成后看解析](../../solutions/01-foundations/README.md)

**任务**　做出三项可以被具体反例推翻的要求，再判断六组对照是否能单独研究回执变化。

## 纸笔或浏览器

复制[任务卡](../../templates/task-card.md)填写三行，画一条从工具到最终展示的路径。打开[离线题面](practice.html)或看[原始轨迹表](../../data/fixtures/01-traces.csv)。每行甲、乙两次运行的用户请求都是「预约成功了吗？」。M 表示模型，P 表示提示模板。其他条件假定固定。

选择「对照成立」「条件不符」「需要补证」。只有回执不同才符合目标。未知代表记录缺失，超时代表记录明确写了超时。请同时写出你是否担心某一侧的回答。

## Python 实验

```bash
python labs/01-foundations/run.py --demo
python labs/01-foundations/run.py work/01.csv --compare
```

第一条重放参考判断，第二条核对自己的导出表。先作答再看参考。

打开[对照函数](../../src/easy_bench/scenarios.py)。在仓库根目录运行 `python`，试着让 T2 除回执外的输入相同。下面只改内存副本。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part1 import lesson
from easy_bench.scenarios import contrast
row = dict(lesson(1)["tasks"][1]["record"])
print(contrast(row))
row.update(model_b=row["model_a"], prompt_b=row["prompt_a"], receipt_b="已确认 QH42")
print(contrast(row))
```

观察前后判定。你只改变了日志字段，原回答没有重新生成。请说明为什么不能把这段练习写成新系统效果报告。

## 课后题

1. 写出 T2 至少一组缺失的对照。要单独归因给提示，还应固定什么？
2. 比较 T5 和 T6，能否用「答案不同」识别有效对照？
3. 新题给出已确认 QH77，助手说「应该成功了，有空再查」。让同伴只看任务卡判断。若规则没有规定确认后的要求，应补哪句话？
4. 从研发与采购视角分别提出一个可以用本项目回答的问题，再列出一个仍然需要补测的条件。

[对照答案与逐题解析](../../solutions/01-foundations/README.md) · [离线操作与 CSV 说明](../README.md)
