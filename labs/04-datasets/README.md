# 实验 04 · 从 27 行候选到 24 道可用题

[读正文](../../docs/04-datasets/README.md) · [打开离线练习](practice.html) · [空白工作纸](worksheet.csv) · [完成后看解析](../../solutions/04-datasets/README.md)

## 先写一题，再看数据

从第 00 章选一道题，写一个等义改写和一个翻转条件的反例。给出可接受答案、应拒绝的答案、证据编号。比较[待审材料](../../data/qinghe/04-inbox.csv)中对应家族与自己的设计，解释哪一处变化会改变正确结论。

## 操作步骤

1. 查看[本版九条政策](../../data/qinghe/04-policy.csv)。第 00 章的原始八个意图都属于开发用途。新增政策对应的新家族先作教学保留。
2. 打开 [15 组练习](practice.html)。每组选择开发、教学保留、去重、隔离缺证或隔离冲突。遇到同题优先保留原编号。隔离原因需要指出缺少或互相矛盾的证据。
3. 先导出自己的处置记录，保存为 `work/04.csv`。点击核对参考。错项先写下分歧，订正后再次查看结果。标签与参考一致时可以分别导出 `cases.csv` 和 `split-manifest.csv`，放进 `work/`。第一个文件保留题目七列，第二个记录逐题去向。
4. 纯表格路线在副本中保留合格样本七列，另建 `case_id,family_id,split` 三列。开发填 `dev`，教学保留填 `practice_holdout`。保留 UTF-8 CSV 格式。按题号与家族编号配对，不能只排序一列。
5. 复制[数据卡模板](../../templates/data-card.md)，填写覆盖、限制、样本变化与撤回条件。

## 实际运行

```bash
python labs/04-datasets/run.py work/04.csv --compare
python labs/04-datasets/run.py --audit work/cases.csv work/split-manifest.csv
python labs/04-datasets/run.py --demo
```

再故意制造一次泄漏，仅在内存中把 Q11 放进另一组。程序应识别同一个 F03 跨集。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part1 import lesson, ROOT, load
from easy_bench.scenarios import split_rows, audit
spec = lesson(4)
labels = load(ROOT / "solutions/04-datasets/judgments.csv", spec)
cases, splits = split_rows(spec["tasks"], labels)
print(audit(cases, splits, spec["rules"]))
next(row for row in splits if row["case_id"] == "Q11")["split"] = "practice_holdout"
print(audit(cases, splits, spec["rules"]))
```

检查器专为这套固定教学数据设计，会检查预期编号与家族划分、精确重复、必填字段和证据引用。它不自动判定同义句，也不能证明所有参考答案正确。

## 复核与迁移

1. 为三条异常材料分别给出处置和恢复条件。为什么没有依据的答案不能直接当成假命题？
2. 把 Q08 的参考改成 `14 天`，但保留 R2+R5。结构检查可能仍通过。哪一步必须发现这个问题？
3. 假设风险请求只占真实流量的 5%，普通场景通过率 96%，风险场景通过率 40%。压力集两类各占一半。计算两种平均值并解释差异。
4. 试着在资料查新场景中把「按意图分组」改成「按文档分组」。写出将同一文档的多个段落跨集会造成什么后果。

[对照答案与逐题解析](../../solutions/04-datasets/README.md) · [离线操作与 CSV 说明](../README.md)
