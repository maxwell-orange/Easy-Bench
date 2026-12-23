# 实验 20 · 从盲评到可以搬走的作品包

[理论教材](../../docs/20-capstone/README.md)　·　[互动页](../../labs/20-capstone/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先建自己的工作区

不装 Python 时直接用[冻结单](freeze.md)、[操作说明](instructions.md)、[政策](rules.csv)、[开发区](dev.csv)、[工作纸](worksheet.csv)。进入保留阶段再开[保留题](practice_holdout.csv)。若选择[离线练习](practice.html)，先独立完成 16 对，再在题号上方填写规则并确认冻结，接着做余下 8 对。漏题时按「冻结规则」会定位到未完成的题号。「另存开发区进度」只导出前 16 对，便于中途改用表格继续。网页不读回此文件，交卷文件仍需包含全部 24 对。一次完整练习关闭前保存原判、规则和个人还原表。

```bash
python labs/20-capstone/run.py --prepare work/blind20
```

这个命令只输出匿名练习资料，不提供答案。两人练习各用一份。个人分歧按题号和候选查原因。未填写理由、重复题号、少题都不能交卷。网页会记录设备的 UTC 冻结时间，交卷揭晓后不再编辑这轮原判。请先保存再刷新。保留区的锁定仅作顺序引导，不要将它当作考试安全功能。

## B　交卷后再做下面的事

以下命令将示范卷作为输入。练自己的作品时替换 `--work` 后的路径。程序只还原个人的 A、B 判断和待复核标记，写入 `08-review/personal.csv`。其他文件均为课程示范。个人报告需要根据自己的原判、严重标记与仲裁结果另写。

```bash
python labs/20-capstone/run.py --work solutions/20-capstone/worksheet.csv --out work/final20
python labs/20-capstone/run.py --verify work/final20
python -B -S work/final20/08-review/recount.py
```

最后一条只针对课程自己导出的示范脚本。核验别人提交的材料时，用自己审阅过的程序读取表格，不直接运行对方提供的代码。`--verify` 只对照标准示范文件，额外文件不评分，自写的项目按评分表人工复核。

## C　用另一种方法复算

先手写一个分类函数，输入两个 0/1，输出四种配对名称。再用[程序](../../src/easy_bench/part5/capstone.py)核对。失败不能跳过。

```python
import sys
from collections import Counter
sys.path.insert(0,"src")
from easy_bench.part5.capstone import observations, pair, leave_one
pairs=pair(observations())
print(Counter(r["result"] for r in pairs))
for part in ("dev","practice_holdout"):
    subset=[r for r in pairs if r["split"]==part]
    print(part,len(subset),[sum(r[k] for r in subset) for k in ("A","B")])
print(min(float(r["points"]) for r in leave_one(pairs)))
```

在网页交卷后切换开发区、保留区和预约切片。选择 Q04、Q08、Q16 回到原始证据。将八项作品都设为可独立复算，再勾选材料风险，观察自查建议怎样变化。提交时按真实材料评分。

## 答辩题

1. 50 次尝试如何变成 48 个位置和 24 对？删掉两个最终失败会改变什么？
2. 找错。「保留区成绩没变化，所以新版在这八题上一点也没变」。列出一条改善和一条退步。
3. 若 Q08 的 B 获申诉改判，其他不动，算术上怎样变？为什么不能直接把这个假设写回报告？
4. 如果工具团队只能补一组实验，优先哪组，如何验收？按[毕业任务书](../../projects/part5.md)完成一条路线。

[交卷后核对](../../solutions/20-capstone/README.md) · [查看毕业项目与评分表](../../projects/part5.md)
