# 实验 10 · 复原选项，统一单位

[理论教材](../../docs/10-reasoning/README.md)　·　[互动页](../../labs/10-reasoning/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　选项重排

在[离线页](practice.html)完成逆序题和数值判断，第一次先别看参考。纸笔可打开[选择题](../../data/fixtures/10-options.csv)，先隐藏 key、original、reversed 三列，按 D、C、B、A 顺序将内容重新编号为 A、B、C、D。用[馆规](../../data/qinghe/04-policy.csv)确定新答案。保存[工作纸](worksheet.csv)时前六行填逆序版的 A～D。

再揭开三列。对每个原键写出新键，分别判原序和逆序。请在表格里多加一列「两次是否选了同一条文字」。下面的片段会校验重排没有改变正确内容，再报告两次实际选中的文字。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part3.reasoning import lesson, reverse_key
for q in lesson()[1]["options"]:
    new = reverse_key(q["key"])
    assert q["key"] == reverse_key(new)
    print(q["id"], q["key"], new, q[q["original"]], q[reverse_key(q["reversed"])])
```

## B　数学题复核

用[数学表](../../data/fixtures/10-numbers.csv)遮住参考数量和理由，自己先算。工作纸后六行使用「通过、数值不符、单位不符、超出容差、待解析」。依次执行命令，比较两张切片表，原始文件不变。

```bash
python labs/10-reasoning/run.py --demo --out work/default10
python labs/10-reasoning/run.py --atol 0.003 --rtol 0.001 --out work/tight10
python labs/10-reasoning/run.py --work solutions/10-reasoning/worksheet.csv
```

网页初次答题按默认协议。结果区选择 K2 查看两份文字，调 N4 的绝对容差至 0.003，再还原 0.005。个人工作纸始终对应默认条件，导出的实验切片表按当前条件生成。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part3.reasoning import lesson, numeric
q = lesson()[1]["numbers"][0]
for value in ["30 分钟", "0.5 小时", "30 人次", "先等 10 分钟，再等 20 分钟"]:
    print(value, numeric(dict(q, output=value))["status"])
```

## C　写一段错误分析

复制[分析模板](../../templates/reasoning.md)。一条记录写 K2，另一条记录写 N5。引用原文，分别说明第一次怀疑、排查方式和仍不能断言的内容。

1. K5 两次都错，是否意味着它固定偏好同一个位置？
2. N5 若人工复核确认正确，默认数值协议的自动通过率、人工补核后的通过率分别是多少？
3. 一道题目标为 0，回答 0.01，只给 1% 相对容差，是否通过？
4. 普通四选一准确率 78%，更难的十选一任务 70%。下一步怎样检验版本有没有退步？

[交卷后核对](../../solutions/10-reasoning/README.md) · [进入第 11 章](../../docs/11-code/README.md)
